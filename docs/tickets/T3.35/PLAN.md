# 🎫 T3.35: What a change touches: `spec impact`

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F4-10](../../specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md)
- [📏 BR-F4-01 One page per item, with its ID](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
- [📏 BR-F4-02 IDs never change and are never reused](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)
- [🗃️ E-F4-01 Specification page](../../specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md)
- [🗃️ E-F4-02 Specification ID](../../specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md)
- [Performance](../../specs/05-non-functional/performance.md)
- [📝 UC-F2-08](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md)
<!-- /ticket:specs -->

## 📑 Summary

`hscaffold spec impact <ID>...` in 18 small tasks: the citation model, four readers (ID search, specification pages, plan tasks, project files), the `SpecImpact` flow that resolves the IDs, sorts and prints, the command class, and three READMEs. Seven test tasks run in the first wave, then the code, then one documentation task per README folder. The command reads only. It reuses `SpecTree`, `SpecDocument` and `SpecIdAllocator` of T3.07 and T3.06, and adds one exception, `SESpecIdUnknown` (exit code 2). Two unavoidable README folders are held by open tickets today: `src/hscaffold/module/spec/` by T5.28 and `src/hscaffold/command/` by T5.07, so the run starts once both have released them.

## 🧐 Assumptions

- The command name `hscaffold spec impact`, the options `--format text|json` and the repeated ID are Proposed in UC-F4-10 and the roadmap row; the ticket takes them as written there, to be confirmed by the owner.
- The 10 second budget for about 1,000 pages and 500 tickets is Proposed in UC-F4-10.
- The ticket graph gives T3.35 the prerequisite T3.07, so the page and ID reading of the checks is taken as merged on `develop`.
- The spec pages of this repository state the exit code 2 for an unknown ID, while the roadmap row says only "non-zero"; the ticket follows UC-F4-10 (2).
- The resolution through the import map (UC-F4-10 step 3) is left to the ticket that delivers the import, as the roadmap row does not name it.
- Two README folders this plan must update are held by open tickets: `src/hscaffold/module/spec/README.md` and its graph by T5.28, `src/hscaffold/command/README.md` and its graph by T5.07. TICKET.md puts code in both folders and TKT-29 asks for their READMEs, so they cannot be planned around: the start rule (TKT-16) makes T3.35 wait until both tickets release them. No other file of the plan is held.
- The plan builds on the state of `feature/tickets` that T5.28 leaves: the kinds of page are read from `src/hscaffold/conf/app.yaml`. No task changes that file.
- The models go in `src/hscaffold/model/module/spec/impact/`, which TICKET.md does not name: D37 and the repository layout put every Pydantic model in `model/<layer>/<folder>/<entity>/`.
- What is no citation is not settled by UC-F4-10. The page that holds the ID, the breadcrumbs, the footers and the `## Contents` table of a folder README are left out, because every allocated ID appears there and "Nothing cites <ID>." could otherwise never be printed.
- In a specification page, an ID in a code fence, in inline code or in an HTML comment is not listed, as the ID check of T3.07 (`spec check`) already leaves it out. In every other file the whole text is searched.
- Only an ID written in upper case is a citation. A link whose text does not name the ID, only its target file, is not listed. The ID given on the command line may be in lower case.
- An ID is allocated when a page holds it or when a record `ids.md` lists it, so a withdrawn ID is still accepted (BR-F4-02).
- Three closest IDs are named for an unknown one, since no page gives a number. When several IDs are given and one is unknown, the whole run is refused with exit code 2 and nothing is listed.
- A line that cites several of the asked IDs is one item that names them all.
- The paths are printed from the project root (`docs/specs/...`), not from the specifications folder as S-F4-01 does, because the list also holds tickets, tests and code.
- A ticket is any text file below `docs/tickets/<ID>/`, its evidence included. A plan task is an object of the json block of `PLAN.md`, and the rest of that file, a rendering of the block, is not listed again.
- A test is a file below a folder named `tests`, `test`, `__tests__` or `e2e`, or whose name is `test_*`, `*_test.*`, `*.test.*` or `*.spec.*`. No page defines it, and the language packs give no such pattern to the specifications module.
- Version control, virtual environments, dependencies, caches, build outputs, `.hscaffold/backups`, nested checkouts, symbolic links and binary files are never read. Their names are class constants, as `TypescriptPack.SKIPPED_FOLDER` is, and not a section of `app.yaml`, which T5.28 holds.
- The option `--folder` is added, as for the other `spec` commands, because `specs.folder` (Proposed in UC-F4-10) is not a key of `harness.yaml` yet.
- With `--format json` and nothing cited, the output is `[]`, so that it is always valid JSON. The warning of an unreadable ticket then goes to the log on stderr only (REQ-T01-04).
- A specification page that is not UTF-8 stops the command with exit code 2, as in `spec check`. Only the tickets and the other files are skipped with a warning (E2 of UC-F4-10).
- The speed test allows 15 seconds for the Proposed budget of 10, the margin that the speed test of `spec check` takes from the Measure of NFR-PERF-03.
- The resolution of a source ID through the import map (step 3 of UC-F4-10) is left out, as TICKET.md says.
- The texts of the container READMEs (`src/hscaffold/module/README.md`, whose table lists the `spec` commands, `src/hscaffold/model/README.md` and `tests/README.md`) belong to no task. A task blocked by one is given it during the run.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K09](#k09), [K10](#k10) | 3 of 3 |
| 3 | [K11](#k11), [K12](#k12), [K16](#k16) | 3 of 3 |
| 4 | [K13](#k13) | 1 of 1 |
| 5 | [K14](#k14) | 1 of 1 |
| 6 | [K15](#k15), [K17](#k17) | 2 of 2 |
| 7 | [K18](#k18) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the citation model and its enums | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the search of IDs in a text | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the citations in the specification pages | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the citations in the tasks of a plan | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the citations in the tickets, the tests and the files | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the spec impact flow, its report, its speed and this repository | 🧪 test-writer | none | [K09](#k09), [K14](#k14) |
| 1 | [K07](#k07) Tests of the spec impact command | 🧪 test-writer | none | [K15](#k15) |
| 2 | [K08](#k08) The citation model and its enums | 🐍 implementer | [K01](#k01) | [K11](#k11), [K12](#k12), [K16](#k16), [K13](#k13), [K14](#k14) |
| 2 | [K09](#k09) The exception of an unknown ID | 🐍 implementer | [K06](#k06) | [K14](#k14) |
| 2 | [K10](#k10) The search of IDs in a text | 🐍 implementer | [K02](#k02) | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) |
| 3 | [K11](#k11) The citations in the specification pages | 🐍 implementer | [K03](#k03), [K08](#k08), [K10](#k10) | [K14](#k14) |
| 3 | [K12](#k12) The citations in the tasks of a plan | 🐍 implementer | [K04](#k04), [K08](#k08), [K10](#k10) | [K13](#k13) |
| 3 | [K16](#k16) README of the specification models | 📝 doc-writer | [K08](#k08) | none |
| 4 | [K13](#k13) The citations in the tickets, the tests and the files | 🐍 implementer | [K05](#k05), [K08](#k08), [K10](#k10), [K12](#k12) | [K14](#k14) |
| 5 | [K14](#k14) The spec impact flow: resolve, sort and print | 🐍 implementer | [K06](#k06), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K13](#k13) | [K15](#k15), [K17](#k17) |
| 6 | [K15](#k15) The spec impact command | 🐍 implementer | [K07](#k07), [K14](#k14) | [K18](#k18) |
| 6 | [K17](#k17) README of the specifications module | 📝 doc-writer | [K14](#k14) | none |
| 7 | [K18](#k18) README of the command line | 📝 doc-writer | [K15](#k15) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the citation model and its enums"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the search of IDs in a text"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the citations in the specification pages"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the citations in the tasks of a plan"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the citations in the tickets, the tests and the files"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the spec impact flow, its report, its speed and this repository"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the spec impact command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>The citation model and its enums"]:::implementer
    K09["K09 · 🐍 implementer<br/>The exception of an unknown ID"]:::implementer
    K10["K10 · 🐍 implementer<br/>The search of IDs in a text"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>The citations in the specification pages"]:::implementer
    K12["K12 · 🐍 implementer<br/>The citations in the tasks of a plan"]:::implementer
    K16["K16 · 📝 doc-writer<br/>README of the specification models"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The citations in the tickets, the tests and the files"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 🐍 implementer<br/>The spec impact flow: resolve, sort and print"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The spec impact command"]:::implementer
    K17["K17 · 📝 doc-writer<br/>README of the specifications module"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>README of the command line"]:::doc_writer
  end
  K01 --> K08
  K06 --> K09
  K02 --> K10
  K03 --> K11
  K08 --> K11
  K10 --> K11
  K04 --> K12
  K08 --> K12
  K10 --> K12
  K08 --> K16
  K05 --> K13
  K08 --> K13
  K10 --> K13
  K12 --> K13
  K06 --> K14
  K08 --> K14
  K09 --> K14
  K10 --> K14
  K11 --> K14
  K13 --> K14
  K07 --> K15
  K14 --> K15
  K14 --> K17
  K15 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the citation model and its enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/impact/test_enums.py`
- `tests/model/module/spec/impact/citation/test_citation.py`

**Done when:** Both files exist and `uv run ruff check tests/model/module/spec/impact` passes. `uv run pytest tests/model/module/spec/impact -n 2` fails only because `hscaffold.model.module.spec.impact` does not exist yet.

**Brief:**

Write the tests of the model of one citation and of the two enums of `hscaffold spec impact`, before the code exists.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (main flow step 4, A1), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). Rules: `AGENT.md` (Tests, Typing), D37 and D38 in its first section.

Follow `tests/model/module/spec/check/finding/test_finding.py` and `tests/model/module/spec/check/test_enums.py`.

1. `test_enums.py`, one class `TestEnums`: the names and values of `SpecCitationKind` and `SpecImpactFormat`, and that each is a `StrEnum`.
2. `citation/test_citation.py`, one class `TestSpecCitation`, with the six tests `AGENT.md` asks of every model (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`) and these: `task` defaults to `None`, a task citation without a `task` and any other kind with one both raise `SESpecCitationInvalidTask`, the texts are stripped, the model is frozen, each exception derives from `SEInvalidSpecCitationException`. The bad values to parametrise are those the interface lists for each field, with the exact exception of each.

Use no mock. Do not create the code.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.spec.impact.enums` (`src/hscaffold/model/module/spec/impact/enums.py`), both enums `@unique` and `StrEnum`:
- `class SpecCitationKind(StrEnum)`: `FILE = "file"`, `PAGE = "page"`, `TASK = "task"`, `TEST = "test"`, `TICKET = "ticket"`.
- `class SpecImpactFormat(StrEnum)`: `JSON = "json"`, `TEXT = "text"`.

Module `hscaffold.model.module.spec.impact.citation.citation` (`src/hscaffold/model/module/spec/impact/citation/citation.py`):
- `class SpecCitation(BaseModel)`, `model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)`.
  - `LINE_MIN: ClassVar[int] = 1`
  - `kind: SpecCitationKind`, required. Takes a member or its value. Anything else raises `SESpecCitationInvalidKind`.
  - `path: str`, required. Relative to the project root, with `/`, stripped. A non-string, an empty text, a backslash, a leading `/`, a drive letter such as `C:/`, or an empty, `.` or `..` segment raises `SESpecCitationInvalidPath`.
  - `line: int`, required, at least `LINE_MIN`. A bool, a non-integer (the text `"3"` included) or a smaller number raises `SESpecCitationInvalidLine`.
  - `ids: List[str]`, required. The asked IDs cited on that line, each stripped, in the order given. A non-list, an empty list, or an item that is no string or is empty raises `SESpecCitationInvalidIds`.
  - `task: Optional[str] = None`. The ID of the plan task, stripped. A non-string or an empty text raises `SESpecCitationInvalidTask`.
  - After validation: `task` is set when `kind` is `TASK`, and `None` for every other kind, else `SESpecCitationInvalidTask`.

Package `hscaffold.model.module.spec.impact.citation.exception` re-exports, from `spec_citation_exceptions.py`:
- `SEInvalidSpecCitationException(SEInvalidModelException)`, then `SESpecCitationInvalidIds`, `SESpecCitationInvalidKind`, `SESpecCitationInvalidLine`, `SESpecCitationInvalidPath`, `SESpecCitationInvalidTask`, each a subclass of it. Each is raised as `<Exception>(cause: str, action: str)`.

A required field set to `None` raises the exception of the field. A missing required field raises Pydantic's `ValidationError`.

### <a id="k02"></a>K02: Tests of the search of IDs in a text

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/impact/search/test_search.py`

**Done when:** The file exists and `uv run ruff check tests/module/spec/impact/search` passes. `uv run pytest tests/module/spec/impact/search -n 2` fails only because `hscaffold.module.spec.impact` does not exist yet.

**Brief:**

Write the tests of `IdSearch`, which finds the asked IDs in a text and gives the line of each, before the code exists.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (step 4, A3), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md). Rules: `AGENT.md` (Tests).

One class `TestIdSearch`. Cover:
- an ID on one line, on several lines, and twice on one line (one entry);
- two asked IDs on one line give one entry holding both, in the order asked, not the order of the text;
- the line numbers count from 1, with `\n` line ends, and the last line without one;
- what does not match, parametrised: `BR-F4-011` and `BR-F4-01-x` and `XBR-F4-01` and `BR-F4-01.2` and `br-f4-01` for the ID `BR-F4-01`, and `D290` and `D29.1` for `D29`;
- what does match: the ID in brackets, before a comma, and before a full stop that ends a sentence;
- an empty text, and a text with no asked ID, give an empty list;
- `grouped` groups pairs given out of order, sorts them by line, and keeps each ID once.

Use no mock. Do not create the code.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.search.search` (`src/hscaffold/module/spec/impact/search/search.py`):
- `class IdSearch`
  - attributes: `spec_ids: List[str]` (the asked IDs, in the order given), `pattern: str` (the regular expression of any of them: `SpecTree.BEFORE`, the escaped IDs as one alternation, `SpecTree.AFTER`, so that no letter, digit, `_` or `-` touches an ID and no dot and digit follow it), `logger: Logger`.
  - `def __init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`
  - `def grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]`: groups pairs of a line and an ID into one entry per line, sorted by line. Each entry holds each ID once, in the order of `spec_ids`.
  - `def in_text(self, text: str) -> List[Tuple[int, List[str]]]`: the lines of the text that hold an asked ID, from 1, as `grouped` gives them. Empty when there is none. A text that holds none of the IDs is refused by a plain `in` test first, before any regular expression.
- It raises nothing. `SpecTree` is `hscaffold.module.spec.tree.tree.SpecTree`, which exists.

### <a id="k03"></a>K03: Tests of the citations in the specification pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/impact/page/test_page.py`

**Done when:** The file exists and `uv run ruff check tests/module/spec/impact/page` passes. `uv run pytest tests/module/spec/impact/page -n 2` fails only because `hscaffold.module.spec.impact` does not exist yet.

**Brief:**

Write the tests of `PageCitations`, which lists the specification pages that cite the asked IDs, before the code exists.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (steps 2 and 4, A2), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [E-F4-01](docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md). Rules: `AGENT.md` (Tests).

Use the existing `CheckProject` of `tests/module/spec/check/helpers.py`: it writes a tree under `tmp_path` whose pages cite nothing outside their navigation and their Contents. Change a page with its `replace` or `write`, find a line with `line_of`. Build the tree with `SpecTree(project.docs)` and `tree.add(path)` for each of `tree.paths()`.

One class `TestPageCitations`. Cover:
- a page that cites the ID in its body is listed with its path from the project root (`docs/specs/...`) and its line, with the kind `page`;
- two pages that cite it are both listed;
- the untouched tree gives an empty list for `BR-F4-01`: the page that holds the ID, the breadcrumbs, the footers and the `## Contents` of a folder README are no citation;
- a footer that links to the neighbour page with its ID in the text is no citation;
- the page of one asked ID that cites another asked ID is listed with that other ID only;
- a folder README that cites the ID outside its `## Contents` is listed;
- an ID in a code fence, in inline code or in an HTML comment is not listed;
- two asked IDs on one line give one citation that holds both.

Use no mock. Do not create the code.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.page.page` (`src/hscaffold/module/spec/impact/page/page.py`):
- `class PageCitations`
  - attributes: `root: Path` (the project root), `search: IdSearch`, `logger: Logger`.
  - `def __init__(self, root: Path, search: IdSearch, logger: Optional[Logger] = None) -> None`
  - `def of_tree(self, tree: SpecTree) -> List[SpecCitation]`: one citation of the kind `SpecCitationKind.PAGE` per line of a document of `tree.documents` that cites an asked ID, in the order of the documents then of the lines. `path` is the file relative to `root`, with `/`. Left out: the ID the page itself holds (`tree.id_of(document)`), the breadcrumb line, the footer line, the lines of the `## Contents` section of a README, and what `SpecDocument.matches` leaves out (code fences, inline code, HTML comments).
- It raises nothing.

It builds on:
- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]` (one entry per line, sorted, the IDs in the order asked), `in_text(self, text: str) -> List[Tuple[int, List[str]]]`.
- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.
- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.
- The existing `hscaffold.module.spec.tree.tree.SpecTree` and `hscaffold.module.spec.tree.document.document.SpecDocument`.

### <a id="k04"></a>K04: Tests of the citations in the tasks of a plan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/impact/plan/test_plan.py`

**Done when:** The file exists and `uv run ruff check tests/module/spec/impact/plan` passes. `uv run pytest tests/module/spec/impact/plan -n 2` fails only because `hscaffold.module.spec.impact` does not exist yet.

**Brief:**

Write the tests of `PlanCitations`, which lists the tasks of a `PLAN.md` that cite the asked IDs, before the code exists.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (steps 2 and 4, E2), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [E-F5-02](docs/specs/02-functional/f05-tickets/data/README.md) (the plan, its task graph is the json block of `PLAN.md`). Rules: `AGENT.md` (Tests), `docs/harness/rules/tkt-3.md` (the json block is the only source of the graph).

One class `TestPlanCitations`. Build each plan text with `json.dumps(tasks, indent=2)` between a &#96;&#96;&#96;&#96; &#96;&#96;&#96;json &#96;&#96;&#96;&#96; line and a &#96;&#96;&#96;&#96; &#96;&#96;&#96; &#96;&#96;&#96;&#96; line, after a status line, a title and a rendered view that repeats the same briefs, as `TicketPlanFile.write` does. Cover:
- an ID in the brief of `K02` gives one citation of the kind `task`, with `task == "K02"`, the path given and the line of the file that holds the brief;
- an ID in two fields of one task on two lines gives two citations of that task, and in two tasks one for each;
- the rendered view above the block is not listed: the same task is never listed twice;
- the key `id` written last in the object still names the right task;
- a compact block on one line gives one citation per task that cites the ID, all with that line;
- a plan whose block holds no asked ID gives an empty list;
- `None` for, parametrised: no json block, a block that is no JSON, a block that is an object and not an array, an item that is no object, an item with no `id`, an `id` that is no text. Each logs one `WARNING` that names the path (`caplog`).

Use no mock. Do not create the code.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.plan.plan` (`src/hscaffold/module/spec/impact/plan/plan.py`):
- `class PlanCitations`
  - attributes: `search: IdSearch`, `logger: Logger`.
  - `def __init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None`
  - `def of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]`: the citations of the tasks of the first json block of a `PLAN.md`. `path` is the file relative to the project root, with `/`, and `text` its content with `\n` line ends. One citation of the kind `SpecCitationKind.TASK` per task and line of the file that holds an asked ID, with `task` set to the `id` of the task, in file order. The rest of the file, which is a rendering of the block, is not read. `None`, after a `WARNING` that names `path`, when there is no json block, or the block is no JSON array of objects that each have a text `id`.
- It raises nothing.

It builds on:
- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]` (one entry per line, sorted, the IDs in the order asked), `in_text(self, text: str) -> List[Tuple[int, List[str]]]` (the lines from 1 that hold an asked ID).
- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.
- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.
- The existing `hscaffold.module.ticket.plan.document.document.TicketPlanFile.JSON_BLOCK`, the compiled pattern of a fenced json block.

### <a id="k05"></a>K05: Tests of the citations in the tickets, the tests and the files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/impact/project/test_project.py`
- `tests/module/spec/impact/project/test_skip.py`
- `tests/module/spec/impact/project/test_warning.py`

**Done when:** The three files exist and `uv run ruff check tests/module/spec/impact/project` passes. `uv run pytest tests/module/spec/impact/project -n 2` fails only because `hscaffold.module.spec.impact` does not exist yet.

**Brief:**

Write the tests of `ProjectCitations`, which walks the project and lists the tickets, plan tasks, tests and other files that cite the asked IDs, before the code exists.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (steps 2 and 4, E2, postconditions), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). Rules: `AGENT.md` (Tests), `docs/harness/rules/tkt-1.md` (a ticket is one folder).

Write the files in `tmp_path`. One class per file.

1. `test_project.py`, `TestProjectCitations`, the kind of each file:
   - `docs/tickets/T1.02/TICKET.md` and any other text file below that folder: `ticket`;
   - a task of `docs/tickets/T1.02/PLAN.md`: `task`, with its `task`, and never listed as a ticket too;
   - `tests/test_a.py`, `src/a/__tests__/b.ts`, `frontend/e2e/c.ts`, `pkg/a_test.go`, `src/b.test.ts`, `src/b.spec.ts`: `test`, parametrised;
   - `src/a.py`, `README.md`, `docs/guide.md`, `docs/tickets/LESSONS.md`, `.github/workflows/ci.yml`, `docs/specs/mockup.html`: `file`, parametrised;
   - the line of each, the path with `/`, a file with `\r\n` line ends, and an empty list when nothing cites the ID.
2. `test_skip.py`, `TestSkippedFiles`, what is never read:
   - every `.md` file below the specifications folder, `ids.md` and `_templates/` included, also with another folder than `docs/specs`;
   - a file below each folder of `SKIPPED_FOLDERS`, and below each of `SKIPPED_PATHS`;
   - a checkout of its own: a folder below the root that holds a `.git` file or folder;
   - a binary file that holds the ID after a null byte, and, outside the tickets, a file that is not UTF-8;
   - a symbolic link to a file (skip the test where links cannot be made).
3. `test_warning.py`, `TestWarning`, what cannot be read (E2):
   - a `TICKET.md` that is not UTF-8 adds one warning that names it, and the citations of the other tickets and files are still listed;
   - a `PLAN.md` that cites the ID and whose json block is broken adds one warning that names it, and its lines are listed as `ticket`;
   - a broken `PLAN.md` that does not hold the ID adds no warning;
   - a ticket folder without the read right adds one warning that names the folder, and the rest is listed (skipped on Windows and for root);
   - `warnings` is empty when all is read, and sorted;
   - each warning is logged at `WARNING` (`caplog`).

Use no mock. Do not create the code.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.project.project` (`src/hscaffold/module/spec/impact/project/project.py`):
- `class ProjectCitations`
  - `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]]`: the folder names never entered, at any depth: `.git`, `.hg`, `.svn`, `.venv`, `venv`, `node_modules`, `__pycache__`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache`, `.tox`, `.nox`, `dist`, `build`.
  - `SKIPPED_PATHS: ClassVar[Tuple[str, ...]] = (".hscaffold/backups",)`: paths from the root never entered.
  - `TEST_FOLDERS: ClassVar[FrozenSet[str]]`: `tests`, `test`, `__tests__`, `e2e`.
  - `TEST_NAME: ClassVar[str] = r"^(?:test_.+|.+[._-]test|.+\.spec)\.[^.]+$"`
  - `PAGE_SUFFIX: ClassVar[str] = ".md"`
  - `HEAD_BYTES: ClassVar[int] = 8192`: the bytes read first. A null byte among them makes the file binary, and it is skipped.
  - attributes: `root: Path`, `folder: str` (the specifications folder relative to the root, with `/`), `search: IdSearch`, `plan: PlanCitations`, `warnings: List[str]` (what could not be read, sorted, filled by `of_project`), `logger: Logger`.
  - `def __init__(self, root: Path, folder: str, search: IdSearch, plan: Optional[PlanCitations] = None, logger: Optional[Logger] = None) -> None`
  - `def kind_of(self, relative: str) -> SpecCitationKind`: the kind of a file from its path relative to the root. `TICKET` below a folder of `docs/tickets/`, then `TEST` when a folder of its path is in `TEST_FOLDERS` or its name matches `TEST_NAME`, else `FILE`. It never gives `PAGE` nor `TASK`.
  - `def of_project(self) -> List[SpecCitation]`: walks the root, resets `warnings`, and gives one citation per line of a text file that holds an asked ID. `docs/tickets/<ID>/PLAN.md` gives the citations of `PlanCitations.of_plan`, of the kind `TASK`. No order is promised.
    - Never read: the `.md` files below `folder` (the pages are read elsewhere), what is below `SKIPPED_FOLDERS` and `SKIPPED_PATHS`, a folder below the root that holds a `.git` entry, a symbolic link, a binary file, and a file outside `docs/tickets/<ID>/` that is not UTF-8.
    - Warnings, each also logged at `WARNING`: `Cannot read {path}. Its citations are not listed.` for a folder or a file the system refuses, and for a `.md` file of a ticket that is not UTF-8. `Cannot read the tasks of {path}. Its lines are listed as the ticket's.` for a `PLAN.md` that holds an asked ID and for which `of_plan` gives `None`. `{path}` is relative to the root, with `/`.
- It raises nothing and writes nothing.

It builds on:
- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]`, `in_text(self, text: str) -> List[Tuple[int, List[str]]]` (the lines from 1 that hold an asked ID, with the IDs of each).
- `hscaffold.module.spec.impact.plan.plan.PlanCitations`: `__init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None`, `of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]`, `None` when the tasks cannot be read.
- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.
- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.
- The existing `hscaffold.module.ticket.flow.TicketFlow.TICKETS_FOLDER` (`docs/tickets`) and `hscaffold.module.ticket.plan.document.document.TicketPlanFile.FILE_NAME` (`PLAN.md`).

### <a id="k06"></a>K06: Tests of the spec impact flow, its report, its speed and this repository

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/impact/helpers.py`
- `tests/module/spec/impact/test_impact.py`
- `tests/module/spec/impact/test_report.py`
- `tests/module/spec/impact/test_speed.py`
- `tests/module/spec/impact/test_repository.py`

**Done when:** The five files exist and `uv run ruff check tests/module/spec/impact/helpers.py tests/module/spec/impact/test_impact.py tests/module/spec/impact/test_report.py tests/module/spec/impact/test_speed.py tests/module/spec/impact/test_repository.py` passes. `uv run pytest` on the four test files fails only because `hscaffold.module.spec.impact` does not exist yet.

**Brief:**

Write the tests of `SpecImpact`, the flow behind `hscaffold spec impact`, before the code exists. They hold the eight acceptance criteria of `docs/tickets/T3.35/TICKET.md` at the module's level.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (all flows), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [E-F4-01](docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [S-F4-01](docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md) (the layout, narrow terminals), [Performance](docs/specs/05-non-functional/performance.md). Rules: `AGENT.md` (Tests).

1. `helpers.py`: `ImpactProject(CheckProject)`, on the existing class of `tests/module/spec/check/helpers.py`, whose pages cite nothing outside their navigation and Contents. It adds a writer of a file relative to the project root, of a `TICKET.md`, and of a `PLAN.md` with a json block, and a method that runs `SpecImpact` with a plain `TerminalConsole(probe=TtyProbe(interactive=False))` (`tests/module/lifecycle/tty.py`) and returns the exit code and what it printed. Do not change `CheckProject`.
2. `test_impact.py`, `TestSpecImpact`:
   - `BR-F4-01` cited by two pages, one ticket and one test gives the four items, in the order page, page, ticket, test, with their lines, and `ExitCode.SUCCESS`;
   - a plan task and a source file are listed after the ticket and after the test, in the order page, ticket, task, test, file;
   - an allocated ID that nothing cites prints exactly `Nothing cites BR-F4-01.` and gives `SUCCESS`, and so does an ID that only a record `ids.md` holds (a withdrawn page);
   - an unallocated ID raises `SESpecIdUnknown`, whose `exit_code` is 2 and whose cause names the ID and the closest IDs (`BR-F4-99` gives `BR-F4-01` and `BR-F4-02` among them), and nothing is printed. One unknown ID among known ones refuses the run, and two unknown ones are both named;
   - several IDs give the union, a line that cites two of them once. An ID given twice, or in lower case, or with spaces, counts once;
   - a ticket that cannot be read (a `TICKET.md` that is not UTF-8) prints a warning line that names it, and the rest is listed;
   - no file changes on any run (`snapshot()` before and after, for a list, an empty list and a refusal), and two runs print the same text;
   - `SESpecModuleOff`, `SESpecFolderMissing` (its cause names `specs.folder`) and `SESpecFolderInvalid` are raised as `spec check` raises them, and `folder="specs"` reads that folder.
3. `test_report.py`, `TestReport`:
   - the exact text lines of each kind as the interface gives them, the two-line form under 80 columns (a probe with `COLUMNS` at 60), and no header in plain mode;
   - the JSON: `json.loads` of the output gives the same items as the text, in the same order, with the keys `kind`, `path`, `line`, `ids` and `task`; nothing cited gives `[]`; with an unreadable ticket the output is still valid JSON and the warning is only in the log (`caplog`).
4. `test_speed.py`, `TestSpeed`: 1,000 pages (`add_pages`) and 500 tickets, each with a `TICKET.md` and a `PLAN.md`, listed in under 15 seconds. The Proposed budget is 10 seconds, and 15 is the margin `tests/module/spec/check/test_speed.py` takes from the Measure of NFR-PERF-03: say so in the docstring.
5. `test_repository.py`, `TestRepository`: on this repository (`Path(__file__).resolve().parents[4]`), `SpecImpact(...).read()` then `PageCitations` lists `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md` among the pages that cite `BR-F4-02`, and not the page of `BR-F4-02` itself. Read only the pages, never the whole checkout.

Use no mock. Do not create the code.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.impact` (`src/hscaffold/module/spec/impact/impact.py`):
- `class SpecImpact(SpecFlow)`, `SpecFlow` being the existing `hscaffold.module.spec.flow.SpecFlow`
  - `COMMAND: ClassVar[str] = "spec impact"`
  - `ORDER: ClassVar[Tuple[SpecCitationKind, ...]] = (PAGE, TICKET, TASK, TEST, FILE)`, the order of the kinds in the list.
  - `CLOSEST_MAX: ClassVar[int] = 3`, the number of closest IDs named for an unknown one.
  - `WIDTH_COLS_MIN: ClassVar[int] = 80`, the width under which a line goes below its path.
  - attributes of `SpecFlow` (`root: Path`, `folder: str`, `console: TerminalConsole`, `roots`), and `warnings: List[str]` (what the last `citations` could not read), `logger: Logger`.
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`
  - `def read(self) -> SpecTree`: normalises the folder and reads every page, with no progress line. Raises `SESpecFolderInvalid`, `SESpecFolderMissing` (cause `Cannot list: {folder} does not exist, the folder of specs.folder.`, action `SpecCheck.MISSING_ACTION`) and `SESpecPageUnreadable`.
  - `def allocated(self, tree: SpecTree) -> Set[str]`: the IDs the pages hold (`tree.by_id`) and those of every record `ids.md` below the folder (`SpecIdAllocator.recorded`), a withdrawn ID included. Raises `SESpecIdRecordUnreadable`.
  - `def resolve(self, spec_ids: Sequence[str], allocated: Set[str]) -> List[str]`: the asked IDs stripped, in upper case, each once, in the order given. Raises `SESpecIdUnknown` when one or more are not allocated: its cause holds, for each in the order asked, `The ID {id} is not allocated. The closest IDs are {a}, {b}, {c}.`, or `The ID {id} is not allocated. No ID is allocated in {folder}.` when there is none.
  - `def citations(self, tree: SpecTree, spec_ids: Sequence[str]) -> List[SpecCitation]`: those of `PageCitations.of_tree` and `ProjectCitations.of_project`, sorted by the place of the kind in `ORDER`, the path, the line, then the task. Sets `warnings`.
  - `def write_report(self, spec_ids: Sequence[str], citations: Sequence[SpecCitation], output_format: SpecImpactFormat) -> None`
    - `TEXT`: first one `console.line(LineKind.WARNING, ...)` per item of `warnings`. On a rich terminal only, a header `{icon} Impact of {ids joined by ", "}  {count} citations`, the icon being `console.theme.command_icon("spec")`. Then one line per citation, written with `console.write`: `{path}  line {line}  {kind}  {ids joined by ", "}`, and for a task `{path}  line {line}  task  {ids joined by ", "} in {task}`. When the width is known and under `WIDTH_COLS_MIN`, `{path}` alone, then the rest on the next line, indented by two spaces. With no citation, `Nothing cites {ids joined by ", "}.`.
    - `JSON`: one `console.write` of a JSON array, `[]` with no citation, whose objects are `citation.model_dump(mode="json")`: the keys `kind`, `path`, `line`, `ids` and `task` (`null` but for a task). Nothing else goes to stdout: the warnings are only in the log.
  - `def impact(self, spec_ids: Sequence[str], output_format: SpecImpactFormat = SpecImpactFormat.TEXT) -> ExitCode`: reads `harness.yaml` (`SpecFlow._spec_config`), reads the tree, resolves the IDs, finds the citations and writes the report. Always `ExitCode.SUCCESS` when it returns. Raises `SELifecycleConfigRefused`, `SESpecModuleOff`, and what `read`, `allocated` and `resolve` raise. It writes no file.

Package `hscaffold.module.spec.exception` gains `SESpecIdUnknown(SESpecError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2), raised as `SESpecIdUnknown(cause: str, action: str)`.

It builds on:
- `hscaffold.module.spec.impact.search.search.IdSearch(spec_ids: Sequence[str], logger: Optional[Logger] = None)`.
- `hscaffold.module.spec.impact.page.page.PageCitations(root: Path, search: IdSearch, logger: Optional[Logger] = None)`, with `of_tree(self, tree: SpecTree) -> List[SpecCitation]`.
- `hscaffold.module.spec.impact.project.project.ProjectCitations(root: Path, folder: str, search: IdSearch, plan: Optional[PlanCitations] = None, logger: Optional[Logger] = None)`, with `of_project(self) -> List[SpecCitation]` and `warnings: List[str]`, whose texts are `Cannot read {path}. Its citations are not listed.` or `Cannot read the tasks of {path}. Its lines are listed as the ticket's.`.
- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str` (from the project root, with `/`), `line: int`, `ids: List[str]`, `task: Optional[str] = None`.
- `hscaffold.model.module.spec.impact.enums`: `SpecCitationKind` (`FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`) and `SpecImpactFormat` (`JSON`, `TEXT`), whose values are the names in lower case.

### <a id="k07"></a>K07: Tests of the spec impact command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/command/spec/test_impact.py`
- `tests/command/spec/test_spec.py`
- `tests/command/spec/impact/test_command.py`

**Done when:** Both files are written and `uv run ruff check tests/command/spec` passes. `uv run pytest tests/command/spec/test_impact.py tests/command/spec/test_spec.py -n 2` fails only because `hscaffold.command.spec.impact` does not exist yet.

**Brief:**

Write the tests of the command `hscaffold spec impact` before the code exists, and add it to the tests of the `spec` group.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (the command, A1, A2, A3, E1), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [Repository layout](docs/specs/03-technical/repository-layout.md) (a command class holds no logic), [REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) (stdout). Rules: `AGENT.md` (Tests, and its first section on the command line).

1. `test_impact.py`, `TestSpecImpactCommand`, written like `tests/command/spec/test_check.py`: a project in `tmp_path` with `harness.yaml` and a small `docs/specs` of at least two business rules under `02-functional/f04-specifications/business-rules/`, run through `HscaffoldCommand().application()` and `ErrorReport().guard`. Keep stdout and stderr apart. Cover:
   - an ID cited by a page and a ticket: both on stdout with their lines, exit code 0;
   - an ID nothing cites: stdout is `Nothing cites <ID>.`, exit code 0;
   - an unallocated ID: exit code 2, stderr names the ID and the closest ones, stdout is empty;
   - `--format json`: `json.loads(stdout)` gives the items; `--format xml` is a usage error, exit code 2;
   - two IDs on the command line give the union;
   - no ID at all is a usage error, exit code 2;
   - `--folder specs` reads that folder;
   - a second run prints the same stdout, and no file of the project changed;
   - the help texts are the pinned ones.
2. `test_spec.py`: add a test that the group holds `impact` with `SpecImpactCommand.HELP`, one that `spec --help` lists it, and change the list of `test_the_names_are_the_pinned_ones` to `["init", "new", "check", "impact"]`. Change nothing else there.

Use no mock. Do not create the code.

Interface (the tests and the code meet on it): Module `hscaffold.command.spec.impact` (`src/hscaffold/command/spec/impact.py`):
- `class SpecImpactCommand(LifecycleCommand)`, the base being the existing `hscaffold.command.lifecycle.lifecycle.LifecycleCommand`
  - `NAME: ClassVar[str] = "impact"`
  - `HELP: ClassVar[str] = "List every page, ticket, task, test and file that cites an ID."`
  - `ID_HELP: ClassVar[str] = "ID to look for, such as BR-F4-08. Repeat it for several."`
  - `FORMAT_HELP: ClassVar[str] = "Format of the list, text or json."`
  - `FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."`
  - `def __init__(self, logger: Optional[Logger] = None) -> None`
  - `def callback(self) -> Callable[..., None]`: gives the bound `impact` method.
  - `def impact(self, ctx: typer.Context, spec_ids: Annotated[List[str], typer.Argument(metavar="ID", help=SpecImpactCommand.ID_HELP)], output_format: Annotated[SpecImpactFormat, typer.Option("--format", help=SpecImpactCommand.FORMAT_HELP)] = SpecImpactFormat.TEXT, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecImpactCommand.FOLDER_HELP)] = None) -> None`: calls `SpecImpact(self._roots(), folder).impact(spec_ids, output_format)` and leaves with its exit code.
  - `register(app)` is the inherited one.

`hscaffold.command.spec.spec.SpecCommand.register` adds it to the `spec` group after `check`, with `SpecImpactCommand().register(group)`, so that the commands of the group are `init`, `new`, `check`, `impact`.

It builds on:
- `hscaffold.module.spec.impact.impact.SpecImpact(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`, with `impact(self, spec_ids: Sequence[str], output_format: SpecImpactFormat = SpecImpactFormat.TEXT) -> ExitCode`. In plain mode it prints one line per citation, `{path}  line {line}  {kind}  {ids}`, the path from the project root, or `Nothing cites {ids}.`. With `JSON` it prints an array of objects with the keys `kind`, `path`, `line`, `ids` and `task`. It raises `hscaffold.module.spec.exception.SESpecIdUnknown` (exit code 2), whose cause holds `The ID {id} is not allocated. The closest IDs are {a}, {b}, {c}.`.
- `hscaffold.model.module.spec.impact.enums.SpecImpactFormat`: `JSON = "json"`, `TEXT = "text"`.

### <a id="k08"></a>K08: The citation model and its enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K12](#k12), [K16](#k16), [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/impact/__init__.py`
- `src/hscaffold/model/module/spec/impact/enums.py`
- `src/hscaffold/model/module/spec/impact/citation/__init__.py`
- `src/hscaffold/model/module/spec/impact/citation/citation.py`
- `src/hscaffold/model/module/spec/impact/citation/exception/__init__.py`
- `src/hscaffold/model/module/spec/impact/citation/exception/spec_citation_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/impact -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/spec/impact` and `uv run mypy src/hscaffold/model/module/spec/impact` pass.

**Brief:**

Write the model of one citation of a specification ID, and the two enums of `hscaffold spec impact`.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (main flow step 4, A1), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). Rules: `AGENT.md` (Pydantic models, Exceptions, Data and enums), D37 and D38 in its first section: a model never logs, imports only `hscaffold.model` and `hscaffold.core.exception`, and has no `@classmethod`.

Follow `src/hscaffold/model/module/spec/check/`: `enums.py`, `finding/finding.py` and `finding/exception/` have the same shape, and the rule of `path` is the one of `SpecFinding.validate_page`. The members of each enum are listed under `Attributes:`. Each `__init__.py` is empty, but for the one of `exception/`, which re-exports the exceptions in a sorted `__all__`.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.spec.impact.enums` (`src/hscaffold/model/module/spec/impact/enums.py`), both enums `@unique` and `StrEnum`:
- `class SpecCitationKind(StrEnum)`: `FILE = "file"`, `PAGE = "page"`, `TASK = "task"`, `TEST = "test"`, `TICKET = "ticket"`.
- `class SpecImpactFormat(StrEnum)`: `JSON = "json"`, `TEXT = "text"`.

Module `hscaffold.model.module.spec.impact.citation.citation` (`src/hscaffold/model/module/spec/impact/citation/citation.py`):
- `class SpecCitation(BaseModel)`, `model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)`.
  - `LINE_MIN: ClassVar[int] = 1`
  - `kind: SpecCitationKind`, required. Takes a member or its value. Anything else raises `SESpecCitationInvalidKind`.
  - `path: str`, required. Relative to the project root, with `/`, stripped. A non-string, an empty text, a backslash, a leading `/`, a drive letter such as `C:/`, or an empty, `.` or `..` segment raises `SESpecCitationInvalidPath`.
  - `line: int`, required, at least `LINE_MIN`. A bool, a non-integer (the text `"3"` included) or a smaller number raises `SESpecCitationInvalidLine`.
  - `ids: List[str]`, required. The asked IDs cited on that line, each stripped, in the order given. A non-list, an empty list, or an item that is no string or is empty raises `SESpecCitationInvalidIds`.
  - `task: Optional[str] = None`. The ID of the plan task, stripped. A non-string or an empty text raises `SESpecCitationInvalidTask`.
  - After validation: `task` is set when `kind` is `TASK`, and `None` for every other kind, else `SESpecCitationInvalidTask`.

Package `hscaffold.model.module.spec.impact.citation.exception` re-exports, from `spec_citation_exceptions.py`:
- `SEInvalidSpecCitationException(SEInvalidModelException)`, then `SESpecCitationInvalidIds`, `SESpecCitationInvalidKind`, `SESpecCitationInvalidLine`, `SESpecCitationInvalidPath`, `SESpecCitationInvalidTask`, each a subclass of it. Each is raised as `<Exception>(cause: str, action: str)`.

A required field set to `None` raises the exception of the field. A missing required field raises Pydantic's `ValidationError`.

### <a id="k09"></a>K09: The exception of an unknown ID

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/exception/__init__.py`
- `src/hscaffold/module/spec/exception/spec_errors.py`

**Done when:** `uv run python -c "from hscaffold.module.spec.exception import SESpecError, SESpecIdUnknown; assert issubclass(SESpecIdUnknown, SESpecError) and SESpecIdUnknown.EXIT_CODE == 2"`, `uv run pytest tests/convention -n 2` and `uv run mypy src/hscaffold/module/spec/exception` pass.

**Brief:**

Add `SESpecIdUnknown` to the family of the specifications errors.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (E1: an unallocated ID exits with 2), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md). Rules: `AGENT.md` (Exceptions).

Put the class in `spec_errors.py` in the sorted place, just after `SESpecIdRecordUnreadable`, with the docstring shape of its neighbours. Its summary line: ``Raised when an ID given to a command is not allocated.`` Re-export it in `exception/__init__.py`, in the import and in the sorted `__all__`. Change no other class.

Interface (the tests and the code meet on it): Package `hscaffold.module.spec.exception`, from `hscaffold.module.spec.exception.spec_errors` (`src/hscaffold/module/spec/exception/spec_errors.py`):
- `class SESpecIdUnknown(SESpecError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2), raised as `SESpecIdUnknown(cause: str, action: str)`, re-exported by the package.

### <a id="k10"></a>K10: The search of IDs in a text

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/impact/__init__.py`
- `src/hscaffold/module/spec/impact/search/__init__.py`
- `src/hscaffold/module/spec/impact/search/search.py`

**Done when:** `uv run pytest tests/module/spec/impact/search -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/impact` and `uv run mypy src/hscaffold/module/spec/impact` pass.

**Brief:**

Create the package `hscaffold.module.spec.impact` and write `IdSearch`, which finds the asked IDs in a text with the line of each. The readers of the pages, the plans and the files all use it.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (step 4, A3), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [Repository layout](docs/specs/03-technical/repository-layout.md), [Performance](docs/specs/05-non-functional/performance.md). Rules: `AGENT.md` (File shape, Logging, Docstrings).

- Build the pattern from `SpecTree.BEFORE` and `SpecTree.AFTER`, so that an ID is recognised here exactly as `spec check` recognises it. Do not write these two patterns again.
- `in_text` is called for every file of a project: leave it at once when none of the IDs is in the text, and count the lines from the line breaks only for a text that has a match. It carries the `Notes:` bullet `- Runs for every event: <where its outcome is logged>.` of `AGENT.md` and stays silent.
- Both `__init__.py` files are empty.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.search.search` (`src/hscaffold/module/spec/impact/search/search.py`):
- `class IdSearch`
  - attributes: `spec_ids: List[str]` (the asked IDs, in the order given), `pattern: str` (the regular expression of any of them: `SpecTree.BEFORE`, the escaped IDs as one alternation, `SpecTree.AFTER`, so that no letter, digit, `_` or `-` touches an ID and no dot and digit follow it), `logger: Logger`.
  - `def __init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`
  - `def grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]`: groups pairs of a line and an ID into one entry per line, sorted by line. Each entry holds each ID once, in the order of `spec_ids`.
  - `def in_text(self, text: str) -> List[Tuple[int, List[str]]]`: the lines of the text that hold an asked ID, from 1, as `grouped` gives them. Empty when there is none. A text that holds none of the IDs is refused by a plain `in` test first, before any regular expression.
- It raises nothing. `SpecTree` is `hscaffold.module.spec.tree.tree.SpecTree`, which exists.

### <a id="k11"></a>K11: The citations in the specification pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K08](#k08), [K10](#k10) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/impact/page/__init__.py`
- `src/hscaffold/module/spec/impact/page/page.py`

**Done when:** `uv run pytest tests/module/spec/impact/page -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/impact/page` and `uv run mypy src/hscaffold/module/spec/impact/page` pass.

**Brief:**

Write `PageCitations`, which lists the specification pages that cite the asked IDs, from the parsed tree of T3.07.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (steps 2 and 4, A2), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [E-F4-01](docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md). Rules: `AGENT.md` (File shape, Logging, Docstrings).

- Read the citations with `document.matches(search.pattern)`, which skips code and comments as the ID check does, then group them with `search.grouped`.
- **Every allocated ID is written in its own page, in the Contents of its folder README, in breadcrumbs and in footers.** None of these is a citation, else "Nothing cites" could never be printed. Use `tree.id_of`, `document.breadcrumb()`, `document.footer()`, and `document.sections()` with `SpecDocument.CONTENTS` for a README. Say it under the `Notes:` of the class.
- Change nothing in `SpecTree` or `SpecDocument`.
- `page/__init__.py` is empty.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.page.page` (`src/hscaffold/module/spec/impact/page/page.py`):
- `class PageCitations`
  - attributes: `root: Path` (the project root), `search: IdSearch`, `logger: Logger`.
  - `def __init__(self, root: Path, search: IdSearch, logger: Optional[Logger] = None) -> None`
  - `def of_tree(self, tree: SpecTree) -> List[SpecCitation]`: one citation of the kind `SpecCitationKind.PAGE` per line of a document of `tree.documents` that cites an asked ID, in the order of the documents then of the lines. `path` is the file relative to `root`, with `/`. Left out: the ID the page itself holds (`tree.id_of(document)`), the breadcrumb line, the footer line, the lines of the `## Contents` section of a README, and what `SpecDocument.matches` leaves out (code fences, inline code, HTML comments).
- It raises nothing.

It builds on:
- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]` (one entry per line, sorted, the IDs in the order asked), `in_text(self, text: str) -> List[Tuple[int, List[str]]]`.
- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.
- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.
- The existing `hscaffold.module.spec.tree.tree.SpecTree` and `hscaffold.module.spec.tree.document.document.SpecDocument`.

### <a id="k12"></a>K12: The citations in the tasks of a plan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K08](#k08), [K10](#k10) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/impact/plan/__init__.py`
- `src/hscaffold/module/spec/impact/plan/plan.py`

**Done when:** `uv run pytest tests/module/spec/impact/plan -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/impact/plan` and `uv run mypy src/hscaffold/module/spec/impact/plan` pass.

**Brief:**

Write `PlanCitations`, which lists the tasks of a `PLAN.md` that cite the asked IDs.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (steps 2 and 4, E2), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md). Rules: `AGENT.md` (File shape, Logging, Docstrings), `docs/harness/rules/tkt-3.md` (the json block is the only source of the graph).

- Find the block with `TicketPlanFile.JSON_BLOCK`. Do not write that pattern again, and do not change `module/ticket/`, which T5.07 holds.
- Read the array one item at a time with `json.JSONDecoder().raw_decode`, which gives the end of each object: search the text of each object with `IdSearch.in_text`, and add the lines that come before it in the file. This keeps the line right whatever the order of the keys.
- Do not use `TicketPlanFile.tasks()`: it refuses a whole plan for one bad field, and gives no line.
- Never log the text of a plan, only its path and counts.
- `plan/__init__.py` is empty.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.plan.plan` (`src/hscaffold/module/spec/impact/plan/plan.py`):
- `class PlanCitations`
  - attributes: `search: IdSearch`, `logger: Logger`.
  - `def __init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None`
  - `def of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]`: the citations of the tasks of the first json block of a `PLAN.md`. `path` is the file relative to the project root, with `/`, and `text` its content with `\n` line ends. One citation of the kind `SpecCitationKind.TASK` per task and line of the file that holds an asked ID, with `task` set to the `id` of the task, in file order. The rest of the file, which is a rendering of the block, is not read. `None`, after a `WARNING` that names `path`, when there is no json block, or the block is no JSON array of objects that each have a text `id`.
- It raises nothing.

It builds on:
- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]` (one entry per line, sorted, the IDs in the order asked), `in_text(self, text: str) -> List[Tuple[int, List[str]]]` (the lines from 1 that hold an asked ID).
- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.
- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.
- The existing `hscaffold.module.ticket.plan.document.document.TicketPlanFile.JSON_BLOCK`, the compiled pattern of a fenced json block.

### <a id="k16"></a>K16: README of the specification models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/README.md`
- `src/hscaffold/model/module/spec/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` prints nothing.

**Brief:**

Update the README of the specification models with the citation model, and redraw its graph.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md). Rules: `docs/harness/rules/tkt-29.md`, the `readme` skill (`.claude/skills/readme/`), `AGENT.md` (READMEs, Formatting and prose: British English, no em dash).

Read the code in `src/hscaffold/model/module/spec/impact/` first and write only what it does. Add: the status line of T3.35, the `impact/` row of the overview table, `SpecCitationKind` and `SpecImpactFormat` beside the other enums, the UC-F4-10 row of the delivery table, a business-logic point (one citation is one line of one file, a task citation names its task), a section on how a citation is checked, its rows in the table of fields, its row in the table of exceptions, and its files in the structure. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/spec` and update the sentence on its most connected nodes. Links are relative to the README.

### <a id="k13"></a>K13: The citations in the tickets, the tests and the files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K08](#k08), [K10](#k10), [K12](#k12) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/impact/project/__init__.py`
- `src/hscaffold/module/spec/impact/project/project.py`

**Done when:** `uv run pytest tests/module/spec/impact/project -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/impact/project` and `uv run mypy src/hscaffold/module/spec/impact/project` pass.

**Brief:**

Write `ProjectCitations`, which walks the project once and lists the tickets, plan tasks, tests and other files that cite the asked IDs.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (steps 2 and 4, E2, postconditions), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [Performance](docs/specs/05-non-functional/performance.md). Rules: `AGENT.md` (File shape, Logging, Docstrings, Messages), `docs/harness/rules/tkt-1.md`.

- Use `os.walk(root, onerror=..., followlinks=False)` and remove the skipped folders from the list it walks, so that they are never entered. `onerror` adds the warning of a folder the system refuses.
- Open each file once, in binary: read `HEAD_BYTES`, skip it on a null byte, then read the rest and decode it as UTF-8. Replace `\r\n` by `\n` before searching.
- For `docs/tickets/<ID>/PLAN.md`, call `PlanCitations.of_plan` only when the text holds an asked ID. When it gives `None`, add the warning and list the lines as the ticket's.
- Log each warning at `WARNING` and each skipped file at `DEBUG`, by its path only. **Never log the text of a file.**
- The walk starts no process and writes nothing.
- `project/__init__.py` is empty.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.project.project` (`src/hscaffold/module/spec/impact/project/project.py`):
- `class ProjectCitations`
  - `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]]`: the folder names never entered, at any depth: `.git`, `.hg`, `.svn`, `.venv`, `venv`, `node_modules`, `__pycache__`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache`, `.tox`, `.nox`, `dist`, `build`.
  - `SKIPPED_PATHS: ClassVar[Tuple[str, ...]] = (".hscaffold/backups",)`: paths from the root never entered.
  - `TEST_FOLDERS: ClassVar[FrozenSet[str]]`: `tests`, `test`, `__tests__`, `e2e`.
  - `TEST_NAME: ClassVar[str] = r"^(?:test_.+|.+[._-]test|.+\.spec)\.[^.]+$"`
  - `PAGE_SUFFIX: ClassVar[str] = ".md"`
  - `HEAD_BYTES: ClassVar[int] = 8192`: the bytes read first. A null byte among them makes the file binary, and it is skipped.
  - attributes: `root: Path`, `folder: str` (the specifications folder relative to the root, with `/`), `search: IdSearch`, `plan: PlanCitations`, `warnings: List[str]` (what could not be read, sorted, filled by `of_project`), `logger: Logger`.
  - `def __init__(self, root: Path, folder: str, search: IdSearch, plan: Optional[PlanCitations] = None, logger: Optional[Logger] = None) -> None`
  - `def kind_of(self, relative: str) -> SpecCitationKind`: the kind of a file from its path relative to the root. `TICKET` below a folder of `docs/tickets/`, then `TEST` when a folder of its path is in `TEST_FOLDERS` or its name matches `TEST_NAME`, else `FILE`. It never gives `PAGE` nor `TASK`.
  - `def of_project(self) -> List[SpecCitation]`: walks the root, resets `warnings`, and gives one citation per line of a text file that holds an asked ID. `docs/tickets/<ID>/PLAN.md` gives the citations of `PlanCitations.of_plan`, of the kind `TASK`. No order is promised.
    - Never read: the `.md` files below `folder` (the pages are read elsewhere), what is below `SKIPPED_FOLDERS` and `SKIPPED_PATHS`, a folder below the root that holds a `.git` entry, a symbolic link, a binary file, and a file outside `docs/tickets/<ID>/` that is not UTF-8.
    - Warnings, each also logged at `WARNING`: `Cannot read {path}. Its citations are not listed.` for a folder or a file the system refuses, and for a `.md` file of a ticket that is not UTF-8. `Cannot read the tasks of {path}. Its lines are listed as the ticket's.` for a `PLAN.md` that holds an asked ID and for which `of_plan` gives `None`. `{path}` is relative to the root, with `/`.
- It raises nothing and writes nothing.

It builds on:
- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]`, `in_text(self, text: str) -> List[Tuple[int, List[str]]]` (the lines from 1 that hold an asked ID, with the IDs of each).
- `hscaffold.module.spec.impact.plan.plan.PlanCitations`: `__init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None`, `of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]`, `None` when the tasks cannot be read.
- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.
- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.
- The existing `hscaffold.module.ticket.flow.TicketFlow.TICKETS_FOLDER` (`docs/tickets`) and `hscaffold.module.ticket.plan.document.document.TicketPlanFile.FILE_NAME` (`PLAN.md`).

### <a id="k14"></a>K14: The spec impact flow: resolve, sort and print

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K13](#k13) | [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/impact/impact.py`

**Done when:** `uv run pytest tests/module/spec/impact -n 2`, `uv run pytest tests/module/spec -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec` and `uv run mypy src/hscaffold/module/spec` pass.

**Brief:**

Write `SpecImpact`, the flow behind `hscaffold spec impact`: read the pages, resolve the asked IDs, gather the citations of the two readers, sort them and print them as text or JSON.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (all flows but the import map of step 3), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md) (a withdrawn ID stays allocated), [E-F4-01](docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [S-F4-01](docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md) (the layout), [REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), [REQ-T09-07](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), [Performance](docs/specs/05-non-functional/performance.md). Rules: `AGENT.md` (File shape, Logging, Messages). Use the `exception-and-log-messages` skill for each `raise` and log call.

- Follow `src/hscaffold/module/spec/check/check.py`, which has the same shape, and change nothing in it.
- Find the closest IDs with `difflib.get_close_matches(spec_id, sorted(allocated), n=CLOSEST_MAX, cutoff=0.0)`, so that the same question always gets the same answer. The action of `SESpecIdUnknown` says to run the command again with an allocated ID.
- Branch on `SpecImpactFormat` with `match`.
- `json.dumps` keeps its default `ensure_ascii=True`, so that a terminal with another encoding never breaks the JSON.
- The flow writes no file and asks nothing. The unknown ID is refused before the project is walked.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.impact` (`src/hscaffold/module/spec/impact/impact.py`):
- `class SpecImpact(SpecFlow)`, `SpecFlow` being the existing `hscaffold.module.spec.flow.SpecFlow`
  - `COMMAND: ClassVar[str] = "spec impact"`
  - `ORDER: ClassVar[Tuple[SpecCitationKind, ...]] = (PAGE, TICKET, TASK, TEST, FILE)`, the order of the kinds in the list.
  - `CLOSEST_MAX: ClassVar[int] = 3`, the number of closest IDs named for an unknown one.
  - `WIDTH_COLS_MIN: ClassVar[int] = 80`, the width under which a line goes below its path.
  - attributes of `SpecFlow` (`root: Path`, `folder: str`, `console: TerminalConsole`, `roots`), and `warnings: List[str]` (what the last `citations` could not read), `logger: Logger`.
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`
  - `def read(self) -> SpecTree`: normalises the folder and reads every page, with no progress line. Raises `SESpecFolderInvalid`, `SESpecFolderMissing` (cause `Cannot list: {folder} does not exist, the folder of specs.folder.`, action `SpecCheck.MISSING_ACTION`) and `SESpecPageUnreadable`.
  - `def allocated(self, tree: SpecTree) -> Set[str]`: the IDs the pages hold (`tree.by_id`) and those of every record `ids.md` below the folder (`SpecIdAllocator.recorded`), a withdrawn ID included. Raises `SESpecIdRecordUnreadable`.
  - `def resolve(self, spec_ids: Sequence[str], allocated: Set[str]) -> List[str]`: the asked IDs stripped, in upper case, each once, in the order given. Raises `SESpecIdUnknown` when one or more are not allocated: its cause holds, for each in the order asked, `The ID {id} is not allocated. The closest IDs are {a}, {b}, {c}.`, or `The ID {id} is not allocated. No ID is allocated in {folder}.` when there is none.
  - `def citations(self, tree: SpecTree, spec_ids: Sequence[str]) -> List[SpecCitation]`: those of `PageCitations.of_tree` and `ProjectCitations.of_project`, sorted by the place of the kind in `ORDER`, the path, the line, then the task. Sets `warnings`.
  - `def write_report(self, spec_ids: Sequence[str], citations: Sequence[SpecCitation], output_format: SpecImpactFormat) -> None`
    - `TEXT`: first one `console.line(LineKind.WARNING, ...)` per item of `warnings`. On a rich terminal only, a header `{icon} Impact of {ids joined by ", "}  {count} citations`, the icon being `console.theme.command_icon("spec")`. Then one line per citation, written with `console.write`: `{path}  line {line}  {kind}  {ids joined by ", "}`, and for a task `{path}  line {line}  task  {ids joined by ", "} in {task}`. When the width is known and under `WIDTH_COLS_MIN`, `{path}` alone, then the rest on the next line, indented by two spaces. With no citation, `Nothing cites {ids joined by ", "}.`.
    - `JSON`: one `console.write` of a JSON array, `[]` with no citation, whose objects are `citation.model_dump(mode="json")`: the keys `kind`, `path`, `line`, `ids` and `task` (`null` but for a task). Nothing else goes to stdout: the warnings are only in the log.
  - `def impact(self, spec_ids: Sequence[str], output_format: SpecImpactFormat = SpecImpactFormat.TEXT) -> ExitCode`: reads `harness.yaml` (`SpecFlow._spec_config`), reads the tree, resolves the IDs, finds the citations and writes the report. Always `ExitCode.SUCCESS` when it returns. Raises `SELifecycleConfigRefused`, `SESpecModuleOff`, and what `read`, `allocated` and `resolve` raise. It writes no file.

Package `hscaffold.module.spec.exception` gains `SESpecIdUnknown(SESpecError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2), raised as `SESpecIdUnknown(cause: str, action: str)`.

It builds on:
- `hscaffold.module.spec.impact.search.search.IdSearch(spec_ids: Sequence[str], logger: Optional[Logger] = None)`.
- `hscaffold.module.spec.impact.page.page.PageCitations(root: Path, search: IdSearch, logger: Optional[Logger] = None)`, with `of_tree(self, tree: SpecTree) -> List[SpecCitation]`.
- `hscaffold.module.spec.impact.project.project.ProjectCitations(root: Path, folder: str, search: IdSearch, plan: Optional[PlanCitations] = None, logger: Optional[Logger] = None)`, with `of_project(self) -> List[SpecCitation]` and `warnings: List[str]`, whose texts are `Cannot read {path}. Its citations are not listed.` or `Cannot read the tasks of {path}. Its lines are listed as the ticket's.`.
- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str` (from the project root, with `/`), `line: int`, `ids: List[str]`, `task: Optional[str] = None`.
- `hscaffold.model.module.spec.impact.enums`: `SpecCitationKind` (`FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`) and `SpecImpactFormat` (`JSON`, `TEXT`), whose values are the names in lower case.

### <a id="k15"></a>K15: The spec impact command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K14](#k14) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/spec/impact.py`
- `src/hscaffold/command/spec/spec.py`

**Done when:** `uv run pytest tests/command -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold/command` pass, and `uv run hscaffold spec impact --help` shows the help.

**Brief:**

Write the command class of `hscaffold spec impact` and register it in the `spec` group.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (commands and configuration), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [Repository layout](docs/specs/03-technical/repository-layout.md), [REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md). Rules: the first section of `AGENT.md`: a command class holds no logic (no branch, loop, `try`, `with` or comprehension), and Typer is imported only in `command/`.

- Follow `src/hscaffold/command/rule/hook.py`, a command class of its own file with an enum option, and the `Notes:` of `SpecCommand.check` for the usage and the exit codes: 0 when the list is printed, an empty one included; 1 for a module that is off or a record of IDs that cannot be read; 2 for an ID that is not allocated, no usable `harness.yaml`, a folder that is missing or invalid, a page that is not UTF-8, or a usage error.
- In `spec.py`, change only `SpecCommand.register` (one line after `check`, and its docstring: four sub-commands) and the import.

Interface (the tests and the code meet on it): Module `hscaffold.command.spec.impact` (`src/hscaffold/command/spec/impact.py`):
- `class SpecImpactCommand(LifecycleCommand)`, the base being the existing `hscaffold.command.lifecycle.lifecycle.LifecycleCommand`
  - `NAME: ClassVar[str] = "impact"`
  - `HELP: ClassVar[str] = "List every page, ticket, task, test and file that cites an ID."`
  - `ID_HELP: ClassVar[str] = "ID to look for, such as BR-F4-08. Repeat it for several."`
  - `FORMAT_HELP: ClassVar[str] = "Format of the list, text or json."`
  - `FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."`
  - `def __init__(self, logger: Optional[Logger] = None) -> None`
  - `def callback(self) -> Callable[..., None]`: gives the bound `impact` method.
  - `def impact(self, ctx: typer.Context, spec_ids: Annotated[List[str], typer.Argument(metavar="ID", help=SpecImpactCommand.ID_HELP)], output_format: Annotated[SpecImpactFormat, typer.Option("--format", help=SpecImpactCommand.FORMAT_HELP)] = SpecImpactFormat.TEXT, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecImpactCommand.FOLDER_HELP)] = None) -> None`: calls `SpecImpact(self._roots(), folder).impact(spec_ids, output_format)` and leaves with its exit code.
  - `register(app)` is the inherited one.

`hscaffold.command.spec.spec.SpecCommand.register` adds it to the `spec` group after `check`, with `SpecImpactCommand().register(group)`, so that the commands of the group are `init`, `new`, `check`, `impact`.

It builds on:
- `hscaffold.module.spec.impact.impact.SpecImpact(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`, with `impact(self, spec_ids: Sequence[str], output_format: SpecImpactFormat = SpecImpactFormat.TEXT) -> ExitCode`. In plain mode it prints one line per citation, `{path}  line {line}  {kind}  {ids}`, the path from the project root, or `Nothing cites {ids}.`. With `JSON` it prints an array of objects with the keys `kind`, `path`, `line`, `ids` and `task`. It raises `hscaffold.module.spec.exception.SESpecIdUnknown` (exit code 2), whose cause holds `The ID {id} is not allocated. The closest IDs are {a}, {b}, {c}.`.
- `hscaffold.model.module.spec.impact.enums.SpecImpactFormat`: `JSON = "json"`, `TEXT = "text"`.

### <a id="k17"></a>K17: README of the specifications module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/module/spec/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` prints nothing.

**Brief:**

Update the README of the specifications module with the `spec impact` flow, and redraw its graph.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md). Rules: `docs/harness/rules/tkt-29.md`, the `readme` skill (`.claude/skills/readme/`), `AGENT.md` (READMEs, Formatting and prose: British English, no em dash).

Read the code in `src/hscaffold/module/spec/impact/` first and write only what it does. Add:
- the status of T3.35, the row of UC-F4-10 in the delivery table, and `spec impact` wherever the overview lists the commands and the flows;
- in the business logic: the command only reads, a withdrawn ID stays allocated, and an ID nobody allocated is refused with the closest ones;
- a section "The impact flow" with a Mermaid diagram and its steps: read the pages, resolve the IDs, the citations of the pages (`PageCitations`), of the plan tasks (`PlanCitations`) and of the other files (`ProjectCitations`), sort, print. Say what is no citation (the page of the ID, breadcrumbs, footers, the Contents of a README, code in a page), how a file is told a ticket, a test or a file, what is never read, and what a warning means;
- `SpecImpact`, `IdSearch`, `PageCitations`, `PlanCitations` and `ProjectCitations` in the table of the classes, `SESpecIdUnknown` (exit code 2) in the table of errors, `impact/` in the structure, and the command with `--format` and `--folder`, an example of its output and its exit codes in the usage.

Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec` and update the sentence on its most connected nodes. Links are relative to the README. Keep what T5.28 wrote on `app.yaml` and the templates.

### <a id="k18"></a>K18: README of the command line

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update the README of the command line with `hscaffold spec impact`, and redraw its graph.

Specifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [Repository layout](docs/specs/03-technical/repository-layout.md). Rules: `docs/harness/rules/tkt-29.md`, the `readme` skill (`.claude/skills/readme/`), `AGENT.md` (READMEs, Formatting and prose: British English, no em dash).

Read `src/hscaffold/command/spec/impact.py` and `src/hscaffold/command/spec/spec.py` first and write only what they do. Update: the status note, the UC-F4-10 row of the delivery table, the node of the command in the Mermaid diagram, the `spec` step (four sub-commands, with the arguments, the options and the exit codes 0, 1 and 2 of `impact`), the table of the classes (`SpecImpactCommand`), the structure (`spec/impact.py`), the usage with an example of one ID, of two IDs and of `--format json`, and the related documentation. The name of the command and its options are Proposed in UC-F4-10: say so.

Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command` and update the sentence on its most connected nodes. Links are relative to the README. Keep what T5.07 wrote on `ticket run`.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the citation model and its enums",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/impact/test_enums.py",
      "tests/model/module/spec/impact/citation/test_citation.py"
    ],
    "brief": "Write the tests of the model of one citation and of the two enums of `hscaffold spec impact`, before the code exists.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (main flow step 4, A1), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). Rules: `AGENT.md` (Tests, Typing), D37 and D38 in its first section.\n\nFollow `tests/model/module/spec/check/finding/test_finding.py` and `tests/model/module/spec/check/test_enums.py`.\n\n1. `test_enums.py`, one class `TestEnums`: the names and values of `SpecCitationKind` and `SpecImpactFormat`, and that each is a `StrEnum`.\n2. `citation/test_citation.py`, one class `TestSpecCitation`, with the six tests `AGENT.md` asks of every model (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`) and these: `task` defaults to `None`, a task citation without a `task` and any other kind with one both raise `SESpecCitationInvalidTask`, the texts are stripped, the model is frozen, each exception derives from `SEInvalidSpecCitationException`. The bad values to parametrise are those the interface lists for each field, with the exact exception of each.\n\nUse no mock. Do not create the code.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.spec.impact.enums` (`src/hscaffold/model/module/spec/impact/enums.py`), both enums `@unique` and `StrEnum`:\n- `class SpecCitationKind(StrEnum)`: `FILE = \"file\"`, `PAGE = \"page\"`, `TASK = \"task\"`, `TEST = \"test\"`, `TICKET = \"ticket\"`.\n- `class SpecImpactFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`.\n\nModule `hscaffold.model.module.spec.impact.citation.citation` (`src/hscaffold/model/module/spec/impact/citation/citation.py`):\n- `class SpecCitation(BaseModel)`, `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True)`.\n  - `LINE_MIN: ClassVar[int] = 1`\n  - `kind: SpecCitationKind`, required. Takes a member or its value. Anything else raises `SESpecCitationInvalidKind`.\n  - `path: str`, required. Relative to the project root, with `/`, stripped. A non-string, an empty text, a backslash, a leading `/`, a drive letter such as `C:/`, or an empty, `.` or `..` segment raises `SESpecCitationInvalidPath`.\n  - `line: int`, required, at least `LINE_MIN`. A bool, a non-integer (the text `\"3\"` included) or a smaller number raises `SESpecCitationInvalidLine`.\n  - `ids: List[str]`, required. The asked IDs cited on that line, each stripped, in the order given. A non-list, an empty list, or an item that is no string or is empty raises `SESpecCitationInvalidIds`.\n  - `task: Optional[str] = None`. The ID of the plan task, stripped. A non-string or an empty text raises `SESpecCitationInvalidTask`.\n  - After validation: `task` is set when `kind` is `TASK`, and `None` for every other kind, else `SESpecCitationInvalidTask`.\n\nPackage `hscaffold.model.module.spec.impact.citation.exception` re-exports, from `spec_citation_exceptions.py`:\n- `SEInvalidSpecCitationException(SEInvalidModelException)`, then `SESpecCitationInvalidIds`, `SESpecCitationInvalidKind`, `SESpecCitationInvalidLine`, `SESpecCitationInvalidPath`, `SESpecCitationInvalidTask`, each a subclass of it. Each is raised as `<Exception>(cause: str, action: str)`.\n\nA required field set to `None` raises the exception of the field. A missing required field raises Pydantic's `ValidationError`.",
    "done_when": "Both files exist and `uv run ruff check tests/model/module/spec/impact` passes. `uv run pytest tests/model/module/spec/impact -n 2` fails only because `hscaffold.model.module.spec.impact` does not exist yet.",
    "interface": "Module `hscaffold.model.module.spec.impact.enums` (`src/hscaffold/model/module/spec/impact/enums.py`), both enums `@unique` and `StrEnum`:\n- `class SpecCitationKind(StrEnum)`: `FILE = \"file\"`, `PAGE = \"page\"`, `TASK = \"task\"`, `TEST = \"test\"`, `TICKET = \"ticket\"`.\n- `class SpecImpactFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`.\n\nModule `hscaffold.model.module.spec.impact.citation.citation` (`src/hscaffold/model/module/spec/impact/citation/citation.py`):\n- `class SpecCitation(BaseModel)`, `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True)`.\n  - `LINE_MIN: ClassVar[int] = 1`\n  - `kind: SpecCitationKind`, required. Takes a member or its value. Anything else raises `SESpecCitationInvalidKind`.\n  - `path: str`, required. Relative to the project root, with `/`, stripped. A non-string, an empty text, a backslash, a leading `/`, a drive letter such as `C:/`, or an empty, `.` or `..` segment raises `SESpecCitationInvalidPath`.\n  - `line: int`, required, at least `LINE_MIN`. A bool, a non-integer (the text `\"3\"` included) or a smaller number raises `SESpecCitationInvalidLine`.\n  - `ids: List[str]`, required. The asked IDs cited on that line, each stripped, in the order given. A non-list, an empty list, or an item that is no string or is empty raises `SESpecCitationInvalidIds`.\n  - `task: Optional[str] = None`. The ID of the plan task, stripped. A non-string or an empty text raises `SESpecCitationInvalidTask`.\n  - After validation: `task` is set when `kind` is `TASK`, and `None` for every other kind, else `SESpecCitationInvalidTask`.\n\nPackage `hscaffold.model.module.spec.impact.citation.exception` re-exports, from `spec_citation_exceptions.py`:\n- `SEInvalidSpecCitationException(SEInvalidModelException)`, then `SESpecCitationInvalidIds`, `SESpecCitationInvalidKind`, `SESpecCitationInvalidLine`, `SESpecCitationInvalidPath`, `SESpecCitationInvalidTask`, each a subclass of it. Each is raised as `<Exception>(cause: str, action: str)`.\n\nA required field set to `None` raises the exception of the field. A missing required field raises Pydantic's `ValidationError`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the search of IDs in a text",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/impact/search/test_search.py"
    ],
    "brief": "Write the tests of `IdSearch`, which finds the asked IDs in a text and gives the line of each, before the code exists.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (step 4, A3), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md). Rules: `AGENT.md` (Tests).\n\nOne class `TestIdSearch`. Cover:\n- an ID on one line, on several lines, and twice on one line (one entry);\n- two asked IDs on one line give one entry holding both, in the order asked, not the order of the text;\n- the line numbers count from 1, with `\\n` line ends, and the last line without one;\n- what does not match, parametrised: `BR-F4-011` and `BR-F4-01-x` and `XBR-F4-01` and `BR-F4-01.2` and `br-f4-01` for the ID `BR-F4-01`, and `D290` and `D29.1` for `D29`;\n- what does match: the ID in brackets, before a comma, and before a full stop that ends a sentence;\n- an empty text, and a text with no asked ID, give an empty list;\n- `grouped` groups pairs given out of order, sorts them by line, and keeps each ID once.\n\nUse no mock. Do not create the code.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.search.search` (`src/hscaffold/module/spec/impact/search/search.py`):\n- `class IdSearch`\n  - attributes: `spec_ids: List[str]` (the asked IDs, in the order given), `pattern: str` (the regular expression of any of them: `SpecTree.BEFORE`, the escaped IDs as one alternation, `SpecTree.AFTER`, so that no letter, digit, `_` or `-` touches an ID and no dot and digit follow it), `logger: Logger`.\n  - `def __init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`\n  - `def grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]`: groups pairs of a line and an ID into one entry per line, sorted by line. Each entry holds each ID once, in the order of `spec_ids`.\n  - `def in_text(self, text: str) -> List[Tuple[int, List[str]]]`: the lines of the text that hold an asked ID, from 1, as `grouped` gives them. Empty when there is none. A text that holds none of the IDs is refused by a plain `in` test first, before any regular expression.\n- It raises nothing. `SpecTree` is `hscaffold.module.spec.tree.tree.SpecTree`, which exists.",
    "done_when": "The file exists and `uv run ruff check tests/module/spec/impact/search` passes. `uv run pytest tests/module/spec/impact/search -n 2` fails only because `hscaffold.module.spec.impact` does not exist yet.",
    "interface": "Module `hscaffold.module.spec.impact.search.search` (`src/hscaffold/module/spec/impact/search/search.py`):\n- `class IdSearch`\n  - attributes: `spec_ids: List[str]` (the asked IDs, in the order given), `pattern: str` (the regular expression of any of them: `SpecTree.BEFORE`, the escaped IDs as one alternation, `SpecTree.AFTER`, so that no letter, digit, `_` or `-` touches an ID and no dot and digit follow it), `logger: Logger`.\n  - `def __init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`\n  - `def grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]`: groups pairs of a line and an ID into one entry per line, sorted by line. Each entry holds each ID once, in the order of `spec_ids`.\n  - `def in_text(self, text: str) -> List[Tuple[int, List[str]]]`: the lines of the text that hold an asked ID, from 1, as `grouped` gives them. Empty when there is none. A text that holds none of the IDs is refused by a plain `in` test first, before any regular expression.\n- It raises nothing. `SpecTree` is `hscaffold.module.spec.tree.tree.SpecTree`, which exists.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the citations in the specification pages",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/impact/page/test_page.py"
    ],
    "brief": "Write the tests of `PageCitations`, which lists the specification pages that cite the asked IDs, before the code exists.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (steps 2 and 4, A2), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [E-F4-01](docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md). Rules: `AGENT.md` (Tests).\n\nUse the existing `CheckProject` of `tests/module/spec/check/helpers.py`: it writes a tree under `tmp_path` whose pages cite nothing outside their navigation and their Contents. Change a page with its `replace` or `write`, find a line with `line_of`. Build the tree with `SpecTree(project.docs)` and `tree.add(path)` for each of `tree.paths()`.\n\nOne class `TestPageCitations`. Cover:\n- a page that cites the ID in its body is listed with its path from the project root (`docs/specs/...`) and its line, with the kind `page`;\n- two pages that cite it are both listed;\n- the untouched tree gives an empty list for `BR-F4-01`: the page that holds the ID, the breadcrumbs, the footers and the `## Contents` of a folder README are no citation;\n- a footer that links to the neighbour page with its ID in the text is no citation;\n- the page of one asked ID that cites another asked ID is listed with that other ID only;\n- a folder README that cites the ID outside its `## Contents` is listed;\n- an ID in a code fence, in inline code or in an HTML comment is not listed;\n- two asked IDs on one line give one citation that holds both.\n\nUse no mock. Do not create the code.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.page.page` (`src/hscaffold/module/spec/impact/page/page.py`):\n- `class PageCitations`\n  - attributes: `root: Path` (the project root), `search: IdSearch`, `logger: Logger`.\n  - `def __init__(self, root: Path, search: IdSearch, logger: Optional[Logger] = None) -> None`\n  - `def of_tree(self, tree: SpecTree) -> List[SpecCitation]`: one citation of the kind `SpecCitationKind.PAGE` per line of a document of `tree.documents` that cites an asked ID, in the order of the documents then of the lines. `path` is the file relative to `root`, with `/`. Left out: the ID the page itself holds (`tree.id_of(document)`), the breadcrumb line, the footer line, the lines of the `## Contents` section of a README, and what `SpecDocument.matches` leaves out (code fences, inline code, HTML comments).\n- It raises nothing.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]` (one entry per line, sorted, the IDs in the order asked), `in_text(self, text: str) -> List[Tuple[int, List[str]]]`.\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.\n- The existing `hscaffold.module.spec.tree.tree.SpecTree` and `hscaffold.module.spec.tree.document.document.SpecDocument`.",
    "done_when": "The file exists and `uv run ruff check tests/module/spec/impact/page` passes. `uv run pytest tests/module/spec/impact/page -n 2` fails only because `hscaffold.module.spec.impact` does not exist yet.",
    "interface": "Module `hscaffold.module.spec.impact.page.page` (`src/hscaffold/module/spec/impact/page/page.py`):\n- `class PageCitations`\n  - attributes: `root: Path` (the project root), `search: IdSearch`, `logger: Logger`.\n  - `def __init__(self, root: Path, search: IdSearch, logger: Optional[Logger] = None) -> None`\n  - `def of_tree(self, tree: SpecTree) -> List[SpecCitation]`: one citation of the kind `SpecCitationKind.PAGE` per line of a document of `tree.documents` that cites an asked ID, in the order of the documents then of the lines. `path` is the file relative to `root`, with `/`. Left out: the ID the page itself holds (`tree.id_of(document)`), the breadcrumb line, the footer line, the lines of the `## Contents` section of a README, and what `SpecDocument.matches` leaves out (code fences, inline code, HTML comments).\n- It raises nothing.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]` (one entry per line, sorted, the IDs in the order asked), `in_text(self, text: str) -> List[Tuple[int, List[str]]]`.\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.\n- The existing `hscaffold.module.spec.tree.tree.SpecTree` and `hscaffold.module.spec.tree.document.document.SpecDocument`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the citations in the tasks of a plan",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/impact/plan/test_plan.py"
    ],
    "brief": "Write the tests of `PlanCitations`, which lists the tasks of a `PLAN.md` that cite the asked IDs, before the code exists.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (steps 2 and 4, E2), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [E-F5-02](docs/specs/02-functional/f05-tickets/data/README.md) (the plan, its task graph is the json block of `PLAN.md`). Rules: `AGENT.md` (Tests), `docs/harness/rules/tkt-3.md` (the json block is the only source of the graph).\n\nOne class `TestPlanCitations`. Build each plan text with `json.dumps(tasks, indent=2)` between a ```` ```json ```` line and a ```` ``` ```` line, after a status line, a title and a rendered view that repeats the same briefs, as `TicketPlanFile.write` does. Cover:\n- an ID in the brief of `K02` gives one citation of the kind `task`, with `task == \"K02\"`, the path given and the line of the file that holds the brief;\n- an ID in two fields of one task on two lines gives two citations of that task, and in two tasks one for each;\n- the rendered view above the block is not listed: the same task is never listed twice;\n- the key `id` written last in the object still names the right task;\n- a compact block on one line gives one citation per task that cites the ID, all with that line;\n- a plan whose block holds no asked ID gives an empty list;\n- `None` for, parametrised: no json block, a block that is no JSON, a block that is an object and not an array, an item that is no object, an item with no `id`, an `id` that is no text. Each logs one `WARNING` that names the path (`caplog`).\n\nUse no mock. Do not create the code.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.plan.plan` (`src/hscaffold/module/spec/impact/plan/plan.py`):\n- `class PlanCitations`\n  - attributes: `search: IdSearch`, `logger: Logger`.\n  - `def __init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None`\n  - `def of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]`: the citations of the tasks of the first json block of a `PLAN.md`. `path` is the file relative to the project root, with `/`, and `text` its content with `\\n` line ends. One citation of the kind `SpecCitationKind.TASK` per task and line of the file that holds an asked ID, with `task` set to the `id` of the task, in file order. The rest of the file, which is a rendering of the block, is not read. `None`, after a `WARNING` that names `path`, when there is no json block, or the block is no JSON array of objects that each have a text `id`.\n- It raises nothing.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]` (one entry per line, sorted, the IDs in the order asked), `in_text(self, text: str) -> List[Tuple[int, List[str]]]` (the lines from 1 that hold an asked ID).\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.\n- The existing `hscaffold.module.ticket.plan.document.document.TicketPlanFile.JSON_BLOCK`, the compiled pattern of a fenced json block.",
    "done_when": "The file exists and `uv run ruff check tests/module/spec/impact/plan` passes. `uv run pytest tests/module/spec/impact/plan -n 2` fails only because `hscaffold.module.spec.impact` does not exist yet.",
    "interface": "Module `hscaffold.module.spec.impact.plan.plan` (`src/hscaffold/module/spec/impact/plan/plan.py`):\n- `class PlanCitations`\n  - attributes: `search: IdSearch`, `logger: Logger`.\n  - `def __init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None`\n  - `def of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]`: the citations of the tasks of the first json block of a `PLAN.md`. `path` is the file relative to the project root, with `/`, and `text` its content with `\\n` line ends. One citation of the kind `SpecCitationKind.TASK` per task and line of the file that holds an asked ID, with `task` set to the `id` of the task, in file order. The rest of the file, which is a rendering of the block, is not read. `None`, after a `WARNING` that names `path`, when there is no json block, or the block is no JSON array of objects that each have a text `id`.\n- It raises nothing.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]` (one entry per line, sorted, the IDs in the order asked), `in_text(self, text: str) -> List[Tuple[int, List[str]]]` (the lines from 1 that hold an asked ID).\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.\n- The existing `hscaffold.module.ticket.plan.document.document.TicketPlanFile.JSON_BLOCK`, the compiled pattern of a fenced json block.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the citations in the tickets, the tests and the files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/impact/project/test_project.py",
      "tests/module/spec/impact/project/test_skip.py",
      "tests/module/spec/impact/project/test_warning.py"
    ],
    "brief": "Write the tests of `ProjectCitations`, which walks the project and lists the tickets, plan tasks, tests and other files that cite the asked IDs, before the code exists.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (steps 2 and 4, E2, postconditions), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). Rules: `AGENT.md` (Tests), `docs/harness/rules/tkt-1.md` (a ticket is one folder).\n\nWrite the files in `tmp_path`. One class per file.\n\n1. `test_project.py`, `TestProjectCitations`, the kind of each file:\n   - `docs/tickets/T1.02/TICKET.md` and any other text file below that folder: `ticket`;\n   - a task of `docs/tickets/T1.02/PLAN.md`: `task`, with its `task`, and never listed as a ticket too;\n   - `tests/test_a.py`, `src/a/__tests__/b.ts`, `frontend/e2e/c.ts`, `pkg/a_test.go`, `src/b.test.ts`, `src/b.spec.ts`: `test`, parametrised;\n   - `src/a.py`, `README.md`, `docs/guide.md`, `docs/tickets/LESSONS.md`, `.github/workflows/ci.yml`, `docs/specs/mockup.html`: `file`, parametrised;\n   - the line of each, the path with `/`, a file with `\\r\\n` line ends, and an empty list when nothing cites the ID.\n2. `test_skip.py`, `TestSkippedFiles`, what is never read:\n   - every `.md` file below the specifications folder, `ids.md` and `_templates/` included, also with another folder than `docs/specs`;\n   - a file below each folder of `SKIPPED_FOLDERS`, and below each of `SKIPPED_PATHS`;\n   - a checkout of its own: a folder below the root that holds a `.git` file or folder;\n   - a binary file that holds the ID after a null byte, and, outside the tickets, a file that is not UTF-8;\n   - a symbolic link to a file (skip the test where links cannot be made).\n3. `test_warning.py`, `TestWarning`, what cannot be read (E2):\n   - a `TICKET.md` that is not UTF-8 adds one warning that names it, and the citations of the other tickets and files are still listed;\n   - a `PLAN.md` that cites the ID and whose json block is broken adds one warning that names it, and its lines are listed as `ticket`;\n   - a broken `PLAN.md` that does not hold the ID adds no warning;\n   - a ticket folder without the read right adds one warning that names the folder, and the rest is listed (skipped on Windows and for root);\n   - `warnings` is empty when all is read, and sorted;\n   - each warning is logged at `WARNING` (`caplog`).\n\nUse no mock. Do not create the code.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.project.project` (`src/hscaffold/module/spec/impact/project/project.py`):\n- `class ProjectCitations`\n  - `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]]`: the folder names never entered, at any depth: `.git`, `.hg`, `.svn`, `.venv`, `venv`, `node_modules`, `__pycache__`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache`, `.tox`, `.nox`, `dist`, `build`.\n  - `SKIPPED_PATHS: ClassVar[Tuple[str, ...]] = (\".hscaffold/backups\",)`: paths from the root never entered.\n  - `TEST_FOLDERS: ClassVar[FrozenSet[str]]`: `tests`, `test`, `__tests__`, `e2e`.\n  - `TEST_NAME: ClassVar[str] = r\"^(?:test_.+|.+[._-]test|.+\\.spec)\\.[^.]+$\"`\n  - `PAGE_SUFFIX: ClassVar[str] = \".md\"`\n  - `HEAD_BYTES: ClassVar[int] = 8192`: the bytes read first. A null byte among them makes the file binary, and it is skipped.\n  - attributes: `root: Path`, `folder: str` (the specifications folder relative to the root, with `/`), `search: IdSearch`, `plan: PlanCitations`, `warnings: List[str]` (what could not be read, sorted, filled by `of_project`), `logger: Logger`.\n  - `def __init__(self, root: Path, folder: str, search: IdSearch, plan: Optional[PlanCitations] = None, logger: Optional[Logger] = None) -> None`\n  - `def kind_of(self, relative: str) -> SpecCitationKind`: the kind of a file from its path relative to the root. `TICKET` below a folder of `docs/tickets/`, then `TEST` when a folder of its path is in `TEST_FOLDERS` or its name matches `TEST_NAME`, else `FILE`. It never gives `PAGE` nor `TASK`.\n  - `def of_project(self) -> List[SpecCitation]`: walks the root, resets `warnings`, and gives one citation per line of a text file that holds an asked ID. `docs/tickets/<ID>/PLAN.md` gives the citations of `PlanCitations.of_plan`, of the kind `TASK`. No order is promised.\n    - Never read: the `.md` files below `folder` (the pages are read elsewhere), what is below `SKIPPED_FOLDERS` and `SKIPPED_PATHS`, a folder below the root that holds a `.git` entry, a symbolic link, a binary file, and a file outside `docs/tickets/<ID>/` that is not UTF-8.\n    - Warnings, each also logged at `WARNING`: `Cannot read {path}. Its citations are not listed.` for a folder or a file the system refuses, and for a `.md` file of a ticket that is not UTF-8. `Cannot read the tasks of {path}. Its lines are listed as the ticket's.` for a `PLAN.md` that holds an asked ID and for which `of_plan` gives `None`. `{path}` is relative to the root, with `/`.\n- It raises nothing and writes nothing.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]`, `in_text(self, text: str) -> List[Tuple[int, List[str]]]` (the lines from 1 that hold an asked ID, with the IDs of each).\n- `hscaffold.module.spec.impact.plan.plan.PlanCitations`: `__init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None`, `of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]`, `None` when the tasks cannot be read.\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.\n- The existing `hscaffold.module.ticket.flow.TicketFlow.TICKETS_FOLDER` (`docs/tickets`) and `hscaffold.module.ticket.plan.document.document.TicketPlanFile.FILE_NAME` (`PLAN.md`).",
    "done_when": "The three files exist and `uv run ruff check tests/module/spec/impact/project` passes. `uv run pytest tests/module/spec/impact/project -n 2` fails only because `hscaffold.module.spec.impact` does not exist yet.",
    "interface": "Module `hscaffold.module.spec.impact.project.project` (`src/hscaffold/module/spec/impact/project/project.py`):\n- `class ProjectCitations`\n  - `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]]`: the folder names never entered, at any depth: `.git`, `.hg`, `.svn`, `.venv`, `venv`, `node_modules`, `__pycache__`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache`, `.tox`, `.nox`, `dist`, `build`.\n  - `SKIPPED_PATHS: ClassVar[Tuple[str, ...]] = (\".hscaffold/backups\",)`: paths from the root never entered.\n  - `TEST_FOLDERS: ClassVar[FrozenSet[str]]`: `tests`, `test`, `__tests__`, `e2e`.\n  - `TEST_NAME: ClassVar[str] = r\"^(?:test_.+|.+[._-]test|.+\\.spec)\\.[^.]+$\"`\n  - `PAGE_SUFFIX: ClassVar[str] = \".md\"`\n  - `HEAD_BYTES: ClassVar[int] = 8192`: the bytes read first. A null byte among them makes the file binary, and it is skipped.\n  - attributes: `root: Path`, `folder: str` (the specifications folder relative to the root, with `/`), `search: IdSearch`, `plan: PlanCitations`, `warnings: List[str]` (what could not be read, sorted, filled by `of_project`), `logger: Logger`.\n  - `def __init__(self, root: Path, folder: str, search: IdSearch, plan: Optional[PlanCitations] = None, logger: Optional[Logger] = None) -> None`\n  - `def kind_of(self, relative: str) -> SpecCitationKind`: the kind of a file from its path relative to the root. `TICKET` below a folder of `docs/tickets/`, then `TEST` when a folder of its path is in `TEST_FOLDERS` or its name matches `TEST_NAME`, else `FILE`. It never gives `PAGE` nor `TASK`.\n  - `def of_project(self) -> List[SpecCitation]`: walks the root, resets `warnings`, and gives one citation per line of a text file that holds an asked ID. `docs/tickets/<ID>/PLAN.md` gives the citations of `PlanCitations.of_plan`, of the kind `TASK`. No order is promised.\n    - Never read: the `.md` files below `folder` (the pages are read elsewhere), what is below `SKIPPED_FOLDERS` and `SKIPPED_PATHS`, a folder below the root that holds a `.git` entry, a symbolic link, a binary file, and a file outside `docs/tickets/<ID>/` that is not UTF-8.\n    - Warnings, each also logged at `WARNING`: `Cannot read {path}. Its citations are not listed.` for a folder or a file the system refuses, and for a `.md` file of a ticket that is not UTF-8. `Cannot read the tasks of {path}. Its lines are listed as the ticket's.` for a `PLAN.md` that holds an asked ID and for which `of_plan` gives `None`. `{path}` is relative to the root, with `/`.\n- It raises nothing and writes nothing.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]`, `in_text(self, text: str) -> List[Tuple[int, List[str]]]` (the lines from 1 that hold an asked ID, with the IDs of each).\n- `hscaffold.module.spec.impact.plan.plan.PlanCitations`: `__init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None`, `of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]`, `None` when the tasks cannot be read.\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.\n- The existing `hscaffold.module.ticket.flow.TicketFlow.TICKETS_FOLDER` (`docs/tickets`) and `hscaffold.module.ticket.plan.document.document.TicketPlanFile.FILE_NAME` (`PLAN.md`).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the spec impact flow, its report, its speed and this repository",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/impact/helpers.py",
      "tests/module/spec/impact/test_impact.py",
      "tests/module/spec/impact/test_report.py",
      "tests/module/spec/impact/test_speed.py",
      "tests/module/spec/impact/test_repository.py"
    ],
    "brief": "Write the tests of `SpecImpact`, the flow behind `hscaffold spec impact`, before the code exists. They hold the eight acceptance criteria of `docs/tickets/T3.35/TICKET.md` at the module's level.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (all flows), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [E-F4-01](docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [S-F4-01](docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md) (the layout, narrow terminals), [Performance](docs/specs/05-non-functional/performance.md). Rules: `AGENT.md` (Tests).\n\n1. `helpers.py`: `ImpactProject(CheckProject)`, on the existing class of `tests/module/spec/check/helpers.py`, whose pages cite nothing outside their navigation and Contents. It adds a writer of a file relative to the project root, of a `TICKET.md`, and of a `PLAN.md` with a json block, and a method that runs `SpecImpact` with a plain `TerminalConsole(probe=TtyProbe(interactive=False))` (`tests/module/lifecycle/tty.py`) and returns the exit code and what it printed. Do not change `CheckProject`.\n2. `test_impact.py`, `TestSpecImpact`:\n   - `BR-F4-01` cited by two pages, one ticket and one test gives the four items, in the order page, page, ticket, test, with their lines, and `ExitCode.SUCCESS`;\n   - a plan task and a source file are listed after the ticket and after the test, in the order page, ticket, task, test, file;\n   - an allocated ID that nothing cites prints exactly `Nothing cites BR-F4-01.` and gives `SUCCESS`, and so does an ID that only a record `ids.md` holds (a withdrawn page);\n   - an unallocated ID raises `SESpecIdUnknown`, whose `exit_code` is 2 and whose cause names the ID and the closest IDs (`BR-F4-99` gives `BR-F4-01` and `BR-F4-02` among them), and nothing is printed. One unknown ID among known ones refuses the run, and two unknown ones are both named;\n   - several IDs give the union, a line that cites two of them once. An ID given twice, or in lower case, or with spaces, counts once;\n   - a ticket that cannot be read (a `TICKET.md` that is not UTF-8) prints a warning line that names it, and the rest is listed;\n   - no file changes on any run (`snapshot()` before and after, for a list, an empty list and a refusal), and two runs print the same text;\n   - `SESpecModuleOff`, `SESpecFolderMissing` (its cause names `specs.folder`) and `SESpecFolderInvalid` are raised as `spec check` raises them, and `folder=\"specs\"` reads that folder.\n3. `test_report.py`, `TestReport`:\n   - the exact text lines of each kind as the interface gives them, the two-line form under 80 columns (a probe with `COLUMNS` at 60), and no header in plain mode;\n   - the JSON: `json.loads` of the output gives the same items as the text, in the same order, with the keys `kind`, `path`, `line`, `ids` and `task`; nothing cited gives `[]`; with an unreadable ticket the output is still valid JSON and the warning is only in the log (`caplog`).\n4. `test_speed.py`, `TestSpeed`: 1,000 pages (`add_pages`) and 500 tickets, each with a `TICKET.md` and a `PLAN.md`, listed in under 15 seconds. The Proposed budget is 10 seconds, and 15 is the margin `tests/module/spec/check/test_speed.py` takes from the Measure of NFR-PERF-03: say so in the docstring.\n5. `test_repository.py`, `TestRepository`: on this repository (`Path(__file__).resolve().parents[4]`), `SpecImpact(...).read()` then `PageCitations` lists `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md` among the pages that cite `BR-F4-02`, and not the page of `BR-F4-02` itself. Read only the pages, never the whole checkout.\n\nUse no mock. Do not create the code.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.impact` (`src/hscaffold/module/spec/impact/impact.py`):\n- `class SpecImpact(SpecFlow)`, `SpecFlow` being the existing `hscaffold.module.spec.flow.SpecFlow`\n  - `COMMAND: ClassVar[str] = \"spec impact\"`\n  - `ORDER: ClassVar[Tuple[SpecCitationKind, ...]] = (PAGE, TICKET, TASK, TEST, FILE)`, the order of the kinds in the list.\n  - `CLOSEST_MAX: ClassVar[int] = 3`, the number of closest IDs named for an unknown one.\n  - `WIDTH_COLS_MIN: ClassVar[int] = 80`, the width under which a line goes below its path.\n  - attributes of `SpecFlow` (`root: Path`, `folder: str`, `console: TerminalConsole`, `roots`), and `warnings: List[str]` (what the last `citations` could not read), `logger: Logger`.\n  - `def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`\n  - `def read(self) -> SpecTree`: normalises the folder and reads every page, with no progress line. Raises `SESpecFolderInvalid`, `SESpecFolderMissing` (cause `Cannot list: {folder} does not exist, the folder of specs.folder.`, action `SpecCheck.MISSING_ACTION`) and `SESpecPageUnreadable`.\n  - `def allocated(self, tree: SpecTree) -> Set[str]`: the IDs the pages hold (`tree.by_id`) and those of every record `ids.md` below the folder (`SpecIdAllocator.recorded`), a withdrawn ID included. Raises `SESpecIdRecordUnreadable`.\n  - `def resolve(self, spec_ids: Sequence[str], allocated: Set[str]) -> List[str]`: the asked IDs stripped, in upper case, each once, in the order given. Raises `SESpecIdUnknown` when one or more are not allocated: its cause holds, for each in the order asked, `The ID {id} is not allocated. The closest IDs are {a}, {b}, {c}.`, or `The ID {id} is not allocated. No ID is allocated in {folder}.` when there is none.\n  - `def citations(self, tree: SpecTree, spec_ids: Sequence[str]) -> List[SpecCitation]`: those of `PageCitations.of_tree` and `ProjectCitations.of_project`, sorted by the place of the kind in `ORDER`, the path, the line, then the task. Sets `warnings`.\n  - `def write_report(self, spec_ids: Sequence[str], citations: Sequence[SpecCitation], output_format: SpecImpactFormat) -> None`\n    - `TEXT`: first one `console.line(LineKind.WARNING, ...)` per item of `warnings`. On a rich terminal only, a header `{icon} Impact of {ids joined by \", \"}  {count} citations`, the icon being `console.theme.command_icon(\"spec\")`. Then one line per citation, written with `console.write`: `{path}  line {line}  {kind}  {ids joined by \", \"}`, and for a task `{path}  line {line}  task  {ids joined by \", \"} in {task}`. When the width is known and under `WIDTH_COLS_MIN`, `{path}` alone, then the rest on the next line, indented by two spaces. With no citation, `Nothing cites {ids joined by \", \"}.`.\n    - `JSON`: one `console.write` of a JSON array, `[]` with no citation, whose objects are `citation.model_dump(mode=\"json\")`: the keys `kind`, `path`, `line`, `ids` and `task` (`null` but for a task). Nothing else goes to stdout: the warnings are only in the log.\n  - `def impact(self, spec_ids: Sequence[str], output_format: SpecImpactFormat = SpecImpactFormat.TEXT) -> ExitCode`: reads `harness.yaml` (`SpecFlow._spec_config`), reads the tree, resolves the IDs, finds the citations and writes the report. Always `ExitCode.SUCCESS` when it returns. Raises `SELifecycleConfigRefused`, `SESpecModuleOff`, and what `read`, `allocated` and `resolve` raise. It writes no file.\n\nPackage `hscaffold.module.spec.exception` gains `SESpecIdUnknown(SESpecError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2), raised as `SESpecIdUnknown(cause: str, action: str)`.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch(spec_ids: Sequence[str], logger: Optional[Logger] = None)`.\n- `hscaffold.module.spec.impact.page.page.PageCitations(root: Path, search: IdSearch, logger: Optional[Logger] = None)`, with `of_tree(self, tree: SpecTree) -> List[SpecCitation]`.\n- `hscaffold.module.spec.impact.project.project.ProjectCitations(root: Path, folder: str, search: IdSearch, plan: Optional[PlanCitations] = None, logger: Optional[Logger] = None)`, with `of_project(self) -> List[SpecCitation]` and `warnings: List[str]`, whose texts are `Cannot read {path}. Its citations are not listed.` or `Cannot read the tasks of {path}. Its lines are listed as the ticket's.`.\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str` (from the project root, with `/`), `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums`: `SpecCitationKind` (`FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`) and `SpecImpactFormat` (`JSON`, `TEXT`), whose values are the names in lower case.",
    "done_when": "The five files exist and `uv run ruff check tests/module/spec/impact/helpers.py tests/module/spec/impact/test_impact.py tests/module/spec/impact/test_report.py tests/module/spec/impact/test_speed.py tests/module/spec/impact/test_repository.py` passes. `uv run pytest` on the four test files fails only because `hscaffold.module.spec.impact` does not exist yet.",
    "interface": "Module `hscaffold.module.spec.impact.impact` (`src/hscaffold/module/spec/impact/impact.py`):\n- `class SpecImpact(SpecFlow)`, `SpecFlow` being the existing `hscaffold.module.spec.flow.SpecFlow`\n  - `COMMAND: ClassVar[str] = \"spec impact\"`\n  - `ORDER: ClassVar[Tuple[SpecCitationKind, ...]] = (PAGE, TICKET, TASK, TEST, FILE)`, the order of the kinds in the list.\n  - `CLOSEST_MAX: ClassVar[int] = 3`, the number of closest IDs named for an unknown one.\n  - `WIDTH_COLS_MIN: ClassVar[int] = 80`, the width under which a line goes below its path.\n  - attributes of `SpecFlow` (`root: Path`, `folder: str`, `console: TerminalConsole`, `roots`), and `warnings: List[str]` (what the last `citations` could not read), `logger: Logger`.\n  - `def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`\n  - `def read(self) -> SpecTree`: normalises the folder and reads every page, with no progress line. Raises `SESpecFolderInvalid`, `SESpecFolderMissing` (cause `Cannot list: {folder} does not exist, the folder of specs.folder.`, action `SpecCheck.MISSING_ACTION`) and `SESpecPageUnreadable`.\n  - `def allocated(self, tree: SpecTree) -> Set[str]`: the IDs the pages hold (`tree.by_id`) and those of every record `ids.md` below the folder (`SpecIdAllocator.recorded`), a withdrawn ID included. Raises `SESpecIdRecordUnreadable`.\n  - `def resolve(self, spec_ids: Sequence[str], allocated: Set[str]) -> List[str]`: the asked IDs stripped, in upper case, each once, in the order given. Raises `SESpecIdUnknown` when one or more are not allocated: its cause holds, for each in the order asked, `The ID {id} is not allocated. The closest IDs are {a}, {b}, {c}.`, or `The ID {id} is not allocated. No ID is allocated in {folder}.` when there is none.\n  - `def citations(self, tree: SpecTree, spec_ids: Sequence[str]) -> List[SpecCitation]`: those of `PageCitations.of_tree` and `ProjectCitations.of_project`, sorted by the place of the kind in `ORDER`, the path, the line, then the task. Sets `warnings`.\n  - `def write_report(self, spec_ids: Sequence[str], citations: Sequence[SpecCitation], output_format: SpecImpactFormat) -> None`\n    - `TEXT`: first one `console.line(LineKind.WARNING, ...)` per item of `warnings`. On a rich terminal only, a header `{icon} Impact of {ids joined by \", \"}  {count} citations`, the icon being `console.theme.command_icon(\"spec\")`. Then one line per citation, written with `console.write`: `{path}  line {line}  {kind}  {ids joined by \", \"}`, and for a task `{path}  line {line}  task  {ids joined by \", \"} in {task}`. When the width is known and under `WIDTH_COLS_MIN`, `{path}` alone, then the rest on the next line, indented by two spaces. With no citation, `Nothing cites {ids joined by \", \"}.`.\n    - `JSON`: one `console.write` of a JSON array, `[]` with no citation, whose objects are `citation.model_dump(mode=\"json\")`: the keys `kind`, `path`, `line`, `ids` and `task` (`null` but for a task). Nothing else goes to stdout: the warnings are only in the log.\n  - `def impact(self, spec_ids: Sequence[str], output_format: SpecImpactFormat = SpecImpactFormat.TEXT) -> ExitCode`: reads `harness.yaml` (`SpecFlow._spec_config`), reads the tree, resolves the IDs, finds the citations and writes the report. Always `ExitCode.SUCCESS` when it returns. Raises `SELifecycleConfigRefused`, `SESpecModuleOff`, and what `read`, `allocated` and `resolve` raise. It writes no file.\n\nPackage `hscaffold.module.spec.exception` gains `SESpecIdUnknown(SESpecError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2), raised as `SESpecIdUnknown(cause: str, action: str)`.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch(spec_ids: Sequence[str], logger: Optional[Logger] = None)`.\n- `hscaffold.module.spec.impact.page.page.PageCitations(root: Path, search: IdSearch, logger: Optional[Logger] = None)`, with `of_tree(self, tree: SpecTree) -> List[SpecCitation]`.\n- `hscaffold.module.spec.impact.project.project.ProjectCitations(root: Path, folder: str, search: IdSearch, plan: Optional[PlanCitations] = None, logger: Optional[Logger] = None)`, with `of_project(self) -> List[SpecCitation]` and `warnings: List[str]`, whose texts are `Cannot read {path}. Its citations are not listed.` or `Cannot read the tasks of {path}. Its lines are listed as the ticket's.`.\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str` (from the project root, with `/`), `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums`: `SpecCitationKind` (`FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`) and `SpecImpactFormat` (`JSON`, `TEXT`), whose values are the names in lower case.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the spec impact command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/spec/test_impact.py",
      "tests/command/spec/test_spec.py",
      "tests/command/spec/impact/test_command.py"
    ],
    "brief": "Write the tests of the command `hscaffold spec impact` before the code exists, and add it to the tests of the `spec` group.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (the command, A1, A2, A3, E1), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [Repository layout](docs/specs/03-technical/repository-layout.md) (a command class holds no logic), [REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) (stdout). Rules: `AGENT.md` (Tests, and its first section on the command line).\n\n1. `test_impact.py`, `TestSpecImpactCommand`, written like `tests/command/spec/test_check.py`: a project in `tmp_path` with `harness.yaml` and a small `docs/specs` of at least two business rules under `02-functional/f04-specifications/business-rules/`, run through `HscaffoldCommand().application()` and `ErrorReport().guard`. Keep stdout and stderr apart. Cover:\n   - an ID cited by a page and a ticket: both on stdout with their lines, exit code 0;\n   - an ID nothing cites: stdout is `Nothing cites <ID>.`, exit code 0;\n   - an unallocated ID: exit code 2, stderr names the ID and the closest ones, stdout is empty;\n   - `--format json`: `json.loads(stdout)` gives the items; `--format xml` is a usage error, exit code 2;\n   - two IDs on the command line give the union;\n   - no ID at all is a usage error, exit code 2;\n   - `--folder specs` reads that folder;\n   - a second run prints the same stdout, and no file of the project changed;\n   - the help texts are the pinned ones.\n2. `test_spec.py`: add a test that the group holds `impact` with `SpecImpactCommand.HELP`, one that `spec --help` lists it, and change the list of `test_the_names_are_the_pinned_ones` to `[\"init\", \"new\", \"check\", \"impact\"]`. Change nothing else there.\n\nUse no mock. Do not create the code.\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.spec.impact` (`src/hscaffold/command/spec/impact.py`):\n- `class SpecImpactCommand(LifecycleCommand)`, the base being the existing `hscaffold.command.lifecycle.lifecycle.LifecycleCommand`\n  - `NAME: ClassVar[str] = \"impact\"`\n  - `HELP: ClassVar[str] = \"List every page, ticket, task, test and file that cites an ID.\"`\n  - `ID_HELP: ClassVar[str] = \"ID to look for, such as BR-F4-08. Repeat it for several.\"`\n  - `FORMAT_HELP: ClassVar[str] = \"Format of the list, text or json.\"`\n  - `FOLDER_HELP: ClassVar[str] = \"Folder of the specifications, docs/specs when omitted.\"`\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def callback(self) -> Callable[..., None]`: gives the bound `impact` method.\n  - `def impact(self, ctx: typer.Context, spec_ids: Annotated[List[str], typer.Argument(metavar=\"ID\", help=SpecImpactCommand.ID_HELP)], output_format: Annotated[SpecImpactFormat, typer.Option(\"--format\", help=SpecImpactCommand.FORMAT_HELP)] = SpecImpactFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecImpactCommand.FOLDER_HELP)] = None) -> None`: calls `SpecImpact(self._roots(), folder).impact(spec_ids, output_format)` and leaves with its exit code.\n  - `register(app)` is the inherited one.\n\n`hscaffold.command.spec.spec.SpecCommand.register` adds it to the `spec` group after `check`, with `SpecImpactCommand().register(group)`, so that the commands of the group are `init`, `new`, `check`, `impact`.\n\nIt builds on:\n- `hscaffold.module.spec.impact.impact.SpecImpact(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`, with `impact(self, spec_ids: Sequence[str], output_format: SpecImpactFormat = SpecImpactFormat.TEXT) -> ExitCode`. In plain mode it prints one line per citation, `{path}  line {line}  {kind}  {ids}`, the path from the project root, or `Nothing cites {ids}.`. With `JSON` it prints an array of objects with the keys `kind`, `path`, `line`, `ids` and `task`. It raises `hscaffold.module.spec.exception.SESpecIdUnknown` (exit code 2), whose cause holds `The ID {id} is not allocated. The closest IDs are {a}, {b}, {c}.`.\n- `hscaffold.model.module.spec.impact.enums.SpecImpactFormat`: `JSON = \"json\"`, `TEXT = \"text\"`.",
    "done_when": "Both files are written and `uv run ruff check tests/command/spec` passes. `uv run pytest tests/command/spec/test_impact.py tests/command/spec/test_spec.py -n 2` fails only because `hscaffold.command.spec.impact` does not exist yet.",
    "interface": "Module `hscaffold.command.spec.impact` (`src/hscaffold/command/spec/impact.py`):\n- `class SpecImpactCommand(LifecycleCommand)`, the base being the existing `hscaffold.command.lifecycle.lifecycle.LifecycleCommand`\n  - `NAME: ClassVar[str] = \"impact\"`\n  - `HELP: ClassVar[str] = \"List every page, ticket, task, test and file that cites an ID.\"`\n  - `ID_HELP: ClassVar[str] = \"ID to look for, such as BR-F4-08. Repeat it for several.\"`\n  - `FORMAT_HELP: ClassVar[str] = \"Format of the list, text or json.\"`\n  - `FOLDER_HELP: ClassVar[str] = \"Folder of the specifications, docs/specs when omitted.\"`\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def callback(self) -> Callable[..., None]`: gives the bound `impact` method.\n  - `def impact(self, ctx: typer.Context, spec_ids: Annotated[List[str], typer.Argument(metavar=\"ID\", help=SpecImpactCommand.ID_HELP)], output_format: Annotated[SpecImpactFormat, typer.Option(\"--format\", help=SpecImpactCommand.FORMAT_HELP)] = SpecImpactFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecImpactCommand.FOLDER_HELP)] = None) -> None`: calls `SpecImpact(self._roots(), folder).impact(spec_ids, output_format)` and leaves with its exit code.\n  - `register(app)` is the inherited one.\n\n`hscaffold.command.spec.spec.SpecCommand.register` adds it to the `spec` group after `check`, with `SpecImpactCommand().register(group)`, so that the commands of the group are `init`, `new`, `check`, `impact`.\n\nIt builds on:\n- `hscaffold.module.spec.impact.impact.SpecImpact(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`, with `impact(self, spec_ids: Sequence[str], output_format: SpecImpactFormat = SpecImpactFormat.TEXT) -> ExitCode`. In plain mode it prints one line per citation, `{path}  line {line}  {kind}  {ids}`, the path from the project root, or `Nothing cites {ids}.`. With `JSON` it prints an array of objects with the keys `kind`, `path`, `line`, `ids` and `task`. It raises `hscaffold.module.spec.exception.SESpecIdUnknown` (exit code 2), whose cause holds `The ID {id} is not allocated. The closest IDs are {a}, {b}, {c}.`.\n- `hscaffold.model.module.spec.impact.enums.SpecImpactFormat`: `JSON = \"json\"`, `TEXT = \"text\"`.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "The citation model and its enums",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/spec/impact/__init__.py",
      "src/hscaffold/model/module/spec/impact/enums.py",
      "src/hscaffold/model/module/spec/impact/citation/__init__.py",
      "src/hscaffold/model/module/spec/impact/citation/citation.py",
      "src/hscaffold/model/module/spec/impact/citation/exception/__init__.py",
      "src/hscaffold/model/module/spec/impact/citation/exception/spec_citation_exceptions.py"
    ],
    "brief": "Write the model of one citation of a specification ID, and the two enums of `hscaffold spec impact`.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (main flow step 4, A1), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). Rules: `AGENT.md` (Pydantic models, Exceptions, Data and enums), D37 and D38 in its first section: a model never logs, imports only `hscaffold.model` and `hscaffold.core.exception`, and has no `@classmethod`.\n\nFollow `src/hscaffold/model/module/spec/check/`: `enums.py`, `finding/finding.py` and `finding/exception/` have the same shape, and the rule of `path` is the one of `SpecFinding.validate_page`. The members of each enum are listed under `Attributes:`. Each `__init__.py` is empty, but for the one of `exception/`, which re-exports the exceptions in a sorted `__all__`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.spec.impact.enums` (`src/hscaffold/model/module/spec/impact/enums.py`), both enums `@unique` and `StrEnum`:\n- `class SpecCitationKind(StrEnum)`: `FILE = \"file\"`, `PAGE = \"page\"`, `TASK = \"task\"`, `TEST = \"test\"`, `TICKET = \"ticket\"`.\n- `class SpecImpactFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`.\n\nModule `hscaffold.model.module.spec.impact.citation.citation` (`src/hscaffold/model/module/spec/impact/citation/citation.py`):\n- `class SpecCitation(BaseModel)`, `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True)`.\n  - `LINE_MIN: ClassVar[int] = 1`\n  - `kind: SpecCitationKind`, required. Takes a member or its value. Anything else raises `SESpecCitationInvalidKind`.\n  - `path: str`, required. Relative to the project root, with `/`, stripped. A non-string, an empty text, a backslash, a leading `/`, a drive letter such as `C:/`, or an empty, `.` or `..` segment raises `SESpecCitationInvalidPath`.\n  - `line: int`, required, at least `LINE_MIN`. A bool, a non-integer (the text `\"3\"` included) or a smaller number raises `SESpecCitationInvalidLine`.\n  - `ids: List[str]`, required. The asked IDs cited on that line, each stripped, in the order given. A non-list, an empty list, or an item that is no string or is empty raises `SESpecCitationInvalidIds`.\n  - `task: Optional[str] = None`. The ID of the plan task, stripped. A non-string or an empty text raises `SESpecCitationInvalidTask`.\n  - After validation: `task` is set when `kind` is `TASK`, and `None` for every other kind, else `SESpecCitationInvalidTask`.\n\nPackage `hscaffold.model.module.spec.impact.citation.exception` re-exports, from `spec_citation_exceptions.py`:\n- `SEInvalidSpecCitationException(SEInvalidModelException)`, then `SESpecCitationInvalidIds`, `SESpecCitationInvalidKind`, `SESpecCitationInvalidLine`, `SESpecCitationInvalidPath`, `SESpecCitationInvalidTask`, each a subclass of it. Each is raised as `<Exception>(cause: str, action: str)`.\n\nA required field set to `None` raises the exception of the field. A missing required field raises Pydantic's `ValidationError`.",
    "done_when": "`uv run pytest tests/model/module/spec/impact -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/spec/impact` and `uv run mypy src/hscaffold/model/module/spec/impact` pass.",
    "interface": "Module `hscaffold.model.module.spec.impact.enums` (`src/hscaffold/model/module/spec/impact/enums.py`), both enums `@unique` and `StrEnum`:\n- `class SpecCitationKind(StrEnum)`: `FILE = \"file\"`, `PAGE = \"page\"`, `TASK = \"task\"`, `TEST = \"test\"`, `TICKET = \"ticket\"`.\n- `class SpecImpactFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`.\n\nModule `hscaffold.model.module.spec.impact.citation.citation` (`src/hscaffold/model/module/spec/impact/citation/citation.py`):\n- `class SpecCitation(BaseModel)`, `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True)`.\n  - `LINE_MIN: ClassVar[int] = 1`\n  - `kind: SpecCitationKind`, required. Takes a member or its value. Anything else raises `SESpecCitationInvalidKind`.\n  - `path: str`, required. Relative to the project root, with `/`, stripped. A non-string, an empty text, a backslash, a leading `/`, a drive letter such as `C:/`, or an empty, `.` or `..` segment raises `SESpecCitationInvalidPath`.\n  - `line: int`, required, at least `LINE_MIN`. A bool, a non-integer (the text `\"3\"` included) or a smaller number raises `SESpecCitationInvalidLine`.\n  - `ids: List[str]`, required. The asked IDs cited on that line, each stripped, in the order given. A non-list, an empty list, or an item that is no string or is empty raises `SESpecCitationInvalidIds`.\n  - `task: Optional[str] = None`. The ID of the plan task, stripped. A non-string or an empty text raises `SESpecCitationInvalidTask`.\n  - After validation: `task` is set when `kind` is `TASK`, and `None` for every other kind, else `SESpecCitationInvalidTask`.\n\nPackage `hscaffold.model.module.spec.impact.citation.exception` re-exports, from `spec_citation_exceptions.py`:\n- `SEInvalidSpecCitationException(SEInvalidModelException)`, then `SESpecCitationInvalidIds`, `SESpecCitationInvalidKind`, `SESpecCitationInvalidLine`, `SESpecCitationInvalidPath`, `SESpecCitationInvalidTask`, each a subclass of it. Each is raised as `<Exception>(cause: str, action: str)`.\n\nA required field set to `None` raises the exception of the field. A missing required field raises Pydantic's `ValidationError`.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The exception of an unknown ID",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/module/spec/exception/__init__.py",
      "src/hscaffold/module/spec/exception/spec_errors.py"
    ],
    "brief": "Add `SESpecIdUnknown` to the family of the specifications errors.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (E1: an unallocated ID exits with 2), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md). Rules: `AGENT.md` (Exceptions).\n\nPut the class in `spec_errors.py` in the sorted place, just after `SESpecIdRecordUnreadable`, with the docstring shape of its neighbours. Its summary line: ``Raised when an ID given to a command is not allocated.`` Re-export it in `exception/__init__.py`, in the import and in the sorted `__all__`. Change no other class.\n\nInterface (the tests and the code meet on it): Package `hscaffold.module.spec.exception`, from `hscaffold.module.spec.exception.spec_errors` (`src/hscaffold/module/spec/exception/spec_errors.py`):\n- `class SESpecIdUnknown(SESpecError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2), raised as `SESpecIdUnknown(cause: str, action: str)`, re-exported by the package.",
    "done_when": "`uv run python -c \"from hscaffold.module.spec.exception import SESpecError, SESpecIdUnknown; assert issubclass(SESpecIdUnknown, SESpecError) and SESpecIdUnknown.EXIT_CODE == 2\"`, `uv run pytest tests/convention -n 2` and `uv run mypy src/hscaffold/module/spec/exception` pass.",
    "interface": "Package `hscaffold.module.spec.exception`, from `hscaffold.module.spec.exception.spec_errors` (`src/hscaffold/module/spec/exception/spec_errors.py`):\n- `class SESpecIdUnknown(SESpecError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2), raised as `SESpecIdUnknown(cause: str, action: str)`, re-exported by the package.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The search of IDs in a text",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/module/spec/impact/__init__.py",
      "src/hscaffold/module/spec/impact/search/__init__.py",
      "src/hscaffold/module/spec/impact/search/search.py"
    ],
    "brief": "Create the package `hscaffold.module.spec.impact` and write `IdSearch`, which finds the asked IDs in a text with the line of each. The readers of the pages, the plans and the files all use it.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (step 4, A3), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [Repository layout](docs/specs/03-technical/repository-layout.md), [Performance](docs/specs/05-non-functional/performance.md). Rules: `AGENT.md` (File shape, Logging, Docstrings).\n\n- Build the pattern from `SpecTree.BEFORE` and `SpecTree.AFTER`, so that an ID is recognised here exactly as `spec check` recognises it. Do not write these two patterns again.\n- `in_text` is called for every file of a project: leave it at once when none of the IDs is in the text, and count the lines from the line breaks only for a text that has a match. It carries the `Notes:` bullet `- Runs for every event: <where its outcome is logged>.` of `AGENT.md` and stays silent.\n- Both `__init__.py` files are empty.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.search.search` (`src/hscaffold/module/spec/impact/search/search.py`):\n- `class IdSearch`\n  - attributes: `spec_ids: List[str]` (the asked IDs, in the order given), `pattern: str` (the regular expression of any of them: `SpecTree.BEFORE`, the escaped IDs as one alternation, `SpecTree.AFTER`, so that no letter, digit, `_` or `-` touches an ID and no dot and digit follow it), `logger: Logger`.\n  - `def __init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`\n  - `def grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]`: groups pairs of a line and an ID into one entry per line, sorted by line. Each entry holds each ID once, in the order of `spec_ids`.\n  - `def in_text(self, text: str) -> List[Tuple[int, List[str]]]`: the lines of the text that hold an asked ID, from 1, as `grouped` gives them. Empty when there is none. A text that holds none of the IDs is refused by a plain `in` test first, before any regular expression.\n- It raises nothing. `SpecTree` is `hscaffold.module.spec.tree.tree.SpecTree`, which exists.",
    "done_when": "`uv run pytest tests/module/spec/impact/search -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/impact` and `uv run mypy src/hscaffold/module/spec/impact` pass.",
    "interface": "Module `hscaffold.module.spec.impact.search.search` (`src/hscaffold/module/spec/impact/search/search.py`):\n- `class IdSearch`\n  - attributes: `spec_ids: List[str]` (the asked IDs, in the order given), `pattern: str` (the regular expression of any of them: `SpecTree.BEFORE`, the escaped IDs as one alternation, `SpecTree.AFTER`, so that no letter, digit, `_` or `-` touches an ID and no dot and digit follow it), `logger: Logger`.\n  - `def __init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`\n  - `def grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]`: groups pairs of a line and an ID into one entry per line, sorted by line. Each entry holds each ID once, in the order of `spec_ids`.\n  - `def in_text(self, text: str) -> List[Tuple[int, List[str]]]`: the lines of the text that hold an asked ID, from 1, as `grouped` gives them. Empty when there is none. A text that holds none of the IDs is refused by a plain `in` test first, before any regular expression.\n- It raises nothing. `SpecTree` is `hscaffold.module.spec.tree.tree.SpecTree`, which exists.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "The citations in the specification pages",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/impact/page/__init__.py",
      "src/hscaffold/module/spec/impact/page/page.py"
    ],
    "brief": "Write `PageCitations`, which lists the specification pages that cite the asked IDs, from the parsed tree of T3.07.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (steps 2 and 4, A2), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [E-F4-01](docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md). Rules: `AGENT.md` (File shape, Logging, Docstrings).\n\n- Read the citations with `document.matches(search.pattern)`, which skips code and comments as the ID check does, then group them with `search.grouped`.\n- **Every allocated ID is written in its own page, in the Contents of its folder README, in breadcrumbs and in footers.** None of these is a citation, else \"Nothing cites\" could never be printed. Use `tree.id_of`, `document.breadcrumb()`, `document.footer()`, and `document.sections()` with `SpecDocument.CONTENTS` for a README. Say it under the `Notes:` of the class.\n- Change nothing in `SpecTree` or `SpecDocument`.\n- `page/__init__.py` is empty.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.page.page` (`src/hscaffold/module/spec/impact/page/page.py`):\n- `class PageCitations`\n  - attributes: `root: Path` (the project root), `search: IdSearch`, `logger: Logger`.\n  - `def __init__(self, root: Path, search: IdSearch, logger: Optional[Logger] = None) -> None`\n  - `def of_tree(self, tree: SpecTree) -> List[SpecCitation]`: one citation of the kind `SpecCitationKind.PAGE` per line of a document of `tree.documents` that cites an asked ID, in the order of the documents then of the lines. `path` is the file relative to `root`, with `/`. Left out: the ID the page itself holds (`tree.id_of(document)`), the breadcrumb line, the footer line, the lines of the `## Contents` section of a README, and what `SpecDocument.matches` leaves out (code fences, inline code, HTML comments).\n- It raises nothing.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]` (one entry per line, sorted, the IDs in the order asked), `in_text(self, text: str) -> List[Tuple[int, List[str]]]`.\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.\n- The existing `hscaffold.module.spec.tree.tree.SpecTree` and `hscaffold.module.spec.tree.document.document.SpecDocument`.",
    "done_when": "`uv run pytest tests/module/spec/impact/page -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/impact/page` and `uv run mypy src/hscaffold/module/spec/impact/page` pass.",
    "interface": "Module `hscaffold.module.spec.impact.page.page` (`src/hscaffold/module/spec/impact/page/page.py`):\n- `class PageCitations`\n  - attributes: `root: Path` (the project root), `search: IdSearch`, `logger: Logger`.\n  - `def __init__(self, root: Path, search: IdSearch, logger: Optional[Logger] = None) -> None`\n  - `def of_tree(self, tree: SpecTree) -> List[SpecCitation]`: one citation of the kind `SpecCitationKind.PAGE` per line of a document of `tree.documents` that cites an asked ID, in the order of the documents then of the lines. `path` is the file relative to `root`, with `/`. Left out: the ID the page itself holds (`tree.id_of(document)`), the breadcrumb line, the footer line, the lines of the `## Contents` section of a README, and what `SpecDocument.matches` leaves out (code fences, inline code, HTML comments).\n- It raises nothing.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]` (one entry per line, sorted, the IDs in the order asked), `in_text(self, text: str) -> List[Tuple[int, List[str]]]`.\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.\n- The existing `hscaffold.module.spec.tree.tree.SpecTree` and `hscaffold.module.spec.tree.document.document.SpecDocument`.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "The citations in the tasks of a plan",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/impact/plan/__init__.py",
      "src/hscaffold/module/spec/impact/plan/plan.py"
    ],
    "brief": "Write `PlanCitations`, which lists the tasks of a `PLAN.md` that cite the asked IDs.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (steps 2 and 4, E2), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md). Rules: `AGENT.md` (File shape, Logging, Docstrings), `docs/harness/rules/tkt-3.md` (the json block is the only source of the graph).\n\n- Find the block with `TicketPlanFile.JSON_BLOCK`. Do not write that pattern again, and do not change `module/ticket/`, which T5.07 holds.\n- Read the array one item at a time with `json.JSONDecoder().raw_decode`, which gives the end of each object: search the text of each object with `IdSearch.in_text`, and add the lines that come before it in the file. This keeps the line right whatever the order of the keys.\n- Do not use `TicketPlanFile.tasks()`: it refuses a whole plan for one bad field, and gives no line.\n- Never log the text of a plan, only its path and counts.\n- `plan/__init__.py` is empty.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.plan.plan` (`src/hscaffold/module/spec/impact/plan/plan.py`):\n- `class PlanCitations`\n  - attributes: `search: IdSearch`, `logger: Logger`.\n  - `def __init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None`\n  - `def of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]`: the citations of the tasks of the first json block of a `PLAN.md`. `path` is the file relative to the project root, with `/`, and `text` its content with `\\n` line ends. One citation of the kind `SpecCitationKind.TASK` per task and line of the file that holds an asked ID, with `task` set to the `id` of the task, in file order. The rest of the file, which is a rendering of the block, is not read. `None`, after a `WARNING` that names `path`, when there is no json block, or the block is no JSON array of objects that each have a text `id`.\n- It raises nothing.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]` (one entry per line, sorted, the IDs in the order asked), `in_text(self, text: str) -> List[Tuple[int, List[str]]]` (the lines from 1 that hold an asked ID).\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.\n- The existing `hscaffold.module.ticket.plan.document.document.TicketPlanFile.JSON_BLOCK`, the compiled pattern of a fenced json block.",
    "done_when": "`uv run pytest tests/module/spec/impact/plan -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/impact/plan` and `uv run mypy src/hscaffold/module/spec/impact/plan` pass.",
    "interface": "Module `hscaffold.module.spec.impact.plan.plan` (`src/hscaffold/module/spec/impact/plan/plan.py`):\n- `class PlanCitations`\n  - attributes: `search: IdSearch`, `logger: Logger`.\n  - `def __init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None`\n  - `def of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]`: the citations of the tasks of the first json block of a `PLAN.md`. `path` is the file relative to the project root, with `/`, and `text` its content with `\\n` line ends. One citation of the kind `SpecCitationKind.TASK` per task and line of the file that holds an asked ID, with `task` set to the `id` of the task, in file order. The rest of the file, which is a rendering of the block, is not read. `None`, after a `WARNING` that names `path`, when there is no json block, or the block is no JSON array of objects that each have a text `id`.\n- It raises nothing.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]` (one entry per line, sorted, the IDs in the order asked), `in_text(self, text: str) -> List[Tuple[int, List[str]]]` (the lines from 1 that hold an asked ID).\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.\n- The existing `hscaffold.module.ticket.plan.document.document.TicketPlanFile.JSON_BLOCK`, the compiled pattern of a fenced json block.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "README of the specification models",
    "agent": "doc-writer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/model/module/spec/README.md",
      "src/hscaffold/model/module/spec/.graphify/"
    ],
    "brief": "Update the README of the specification models with the citation model, and redraw its graph.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md). Rules: `docs/harness/rules/tkt-29.md`, the `readme` skill (`.claude/skills/readme/`), `AGENT.md` (READMEs, Formatting and prose: British English, no em dash).\n\nRead the code in `src/hscaffold/model/module/spec/impact/` first and write only what it does. Add: the status line of T3.35, the `impact/` row of the overview table, `SpecCitationKind` and `SpecImpactFormat` beside the other enums, the UC-F4-10 row of the delivery table, a business-logic point (one citation is one line of one file, a task citation names its task), a section on how a citation is checked, its rows in the table of fields, its row in the table of exceptions, and its files in the structure. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/spec` and update the sentence on its most connected nodes. Links are relative to the README.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "The citations in the tickets, the tests and the files",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K08",
      "K10",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/spec/impact/project/__init__.py",
      "src/hscaffold/module/spec/impact/project/project.py"
    ],
    "brief": "Write `ProjectCitations`, which walks the project once and lists the tickets, plan tasks, tests and other files that cite the asked IDs.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (steps 2 and 4, E2, postconditions), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [Performance](docs/specs/05-non-functional/performance.md). Rules: `AGENT.md` (File shape, Logging, Docstrings, Messages), `docs/harness/rules/tkt-1.md`.\n\n- Use `os.walk(root, onerror=..., followlinks=False)` and remove the skipped folders from the list it walks, so that they are never entered. `onerror` adds the warning of a folder the system refuses.\n- Open each file once, in binary: read `HEAD_BYTES`, skip it on a null byte, then read the rest and decode it as UTF-8. Replace `\\r\\n` by `\\n` before searching.\n- For `docs/tickets/<ID>/PLAN.md`, call `PlanCitations.of_plan` only when the text holds an asked ID. When it gives `None`, add the warning and list the lines as the ticket's.\n- Log each warning at `WARNING` and each skipped file at `DEBUG`, by its path only. **Never log the text of a file.**\n- The walk starts no process and writes nothing.\n- `project/__init__.py` is empty.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.project.project` (`src/hscaffold/module/spec/impact/project/project.py`):\n- `class ProjectCitations`\n  - `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]]`: the folder names never entered, at any depth: `.git`, `.hg`, `.svn`, `.venv`, `venv`, `node_modules`, `__pycache__`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache`, `.tox`, `.nox`, `dist`, `build`.\n  - `SKIPPED_PATHS: ClassVar[Tuple[str, ...]] = (\".hscaffold/backups\",)`: paths from the root never entered.\n  - `TEST_FOLDERS: ClassVar[FrozenSet[str]]`: `tests`, `test`, `__tests__`, `e2e`.\n  - `TEST_NAME: ClassVar[str] = r\"^(?:test_.+|.+[._-]test|.+\\.spec)\\.[^.]+$\"`\n  - `PAGE_SUFFIX: ClassVar[str] = \".md\"`\n  - `HEAD_BYTES: ClassVar[int] = 8192`: the bytes read first. A null byte among them makes the file binary, and it is skipped.\n  - attributes: `root: Path`, `folder: str` (the specifications folder relative to the root, with `/`), `search: IdSearch`, `plan: PlanCitations`, `warnings: List[str]` (what could not be read, sorted, filled by `of_project`), `logger: Logger`.\n  - `def __init__(self, root: Path, folder: str, search: IdSearch, plan: Optional[PlanCitations] = None, logger: Optional[Logger] = None) -> None`\n  - `def kind_of(self, relative: str) -> SpecCitationKind`: the kind of a file from its path relative to the root. `TICKET` below a folder of `docs/tickets/`, then `TEST` when a folder of its path is in `TEST_FOLDERS` or its name matches `TEST_NAME`, else `FILE`. It never gives `PAGE` nor `TASK`.\n  - `def of_project(self) -> List[SpecCitation]`: walks the root, resets `warnings`, and gives one citation per line of a text file that holds an asked ID. `docs/tickets/<ID>/PLAN.md` gives the citations of `PlanCitations.of_plan`, of the kind `TASK`. No order is promised.\n    - Never read: the `.md` files below `folder` (the pages are read elsewhere), what is below `SKIPPED_FOLDERS` and `SKIPPED_PATHS`, a folder below the root that holds a `.git` entry, a symbolic link, a binary file, and a file outside `docs/tickets/<ID>/` that is not UTF-8.\n    - Warnings, each also logged at `WARNING`: `Cannot read {path}. Its citations are not listed.` for a folder or a file the system refuses, and for a `.md` file of a ticket that is not UTF-8. `Cannot read the tasks of {path}. Its lines are listed as the ticket's.` for a `PLAN.md` that holds an asked ID and for which `of_plan` gives `None`. `{path}` is relative to the root, with `/`.\n- It raises nothing and writes nothing.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]`, `in_text(self, text: str) -> List[Tuple[int, List[str]]]` (the lines from 1 that hold an asked ID, with the IDs of each).\n- `hscaffold.module.spec.impact.plan.plan.PlanCitations`: `__init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None`, `of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]`, `None` when the tasks cannot be read.\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.\n- The existing `hscaffold.module.ticket.flow.TicketFlow.TICKETS_FOLDER` (`docs/tickets`) and `hscaffold.module.ticket.plan.document.document.TicketPlanFile.FILE_NAME` (`PLAN.md`).",
    "done_when": "`uv run pytest tests/module/spec/impact/project -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/impact/project` and `uv run mypy src/hscaffold/module/spec/impact/project` pass.",
    "interface": "Module `hscaffold.module.spec.impact.project.project` (`src/hscaffold/module/spec/impact/project/project.py`):\n- `class ProjectCitations`\n  - `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]]`: the folder names never entered, at any depth: `.git`, `.hg`, `.svn`, `.venv`, `venv`, `node_modules`, `__pycache__`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache`, `.tox`, `.nox`, `dist`, `build`.\n  - `SKIPPED_PATHS: ClassVar[Tuple[str, ...]] = (\".hscaffold/backups\",)`: paths from the root never entered.\n  - `TEST_FOLDERS: ClassVar[FrozenSet[str]]`: `tests`, `test`, `__tests__`, `e2e`.\n  - `TEST_NAME: ClassVar[str] = r\"^(?:test_.+|.+[._-]test|.+\\.spec)\\.[^.]+$\"`\n  - `PAGE_SUFFIX: ClassVar[str] = \".md\"`\n  - `HEAD_BYTES: ClassVar[int] = 8192`: the bytes read first. A null byte among them makes the file binary, and it is skipped.\n  - attributes: `root: Path`, `folder: str` (the specifications folder relative to the root, with `/`), `search: IdSearch`, `plan: PlanCitations`, `warnings: List[str]` (what could not be read, sorted, filled by `of_project`), `logger: Logger`.\n  - `def __init__(self, root: Path, folder: str, search: IdSearch, plan: Optional[PlanCitations] = None, logger: Optional[Logger] = None) -> None`\n  - `def kind_of(self, relative: str) -> SpecCitationKind`: the kind of a file from its path relative to the root. `TICKET` below a folder of `docs/tickets/`, then `TEST` when a folder of its path is in `TEST_FOLDERS` or its name matches `TEST_NAME`, else `FILE`. It never gives `PAGE` nor `TASK`.\n  - `def of_project(self) -> List[SpecCitation]`: walks the root, resets `warnings`, and gives one citation per line of a text file that holds an asked ID. `docs/tickets/<ID>/PLAN.md` gives the citations of `PlanCitations.of_plan`, of the kind `TASK`. No order is promised.\n    - Never read: the `.md` files below `folder` (the pages are read elsewhere), what is below `SKIPPED_FOLDERS` and `SKIPPED_PATHS`, a folder below the root that holds a `.git` entry, a symbolic link, a binary file, and a file outside `docs/tickets/<ID>/` that is not UTF-8.\n    - Warnings, each also logged at `WARNING`: `Cannot read {path}. Its citations are not listed.` for a folder or a file the system refuses, and for a `.md` file of a ticket that is not UTF-8. `Cannot read the tasks of {path}. Its lines are listed as the ticket's.` for a `PLAN.md` that holds an asked ID and for which `of_plan` gives `None`. `{path}` is relative to the root, with `/`.\n- It raises nothing and writes nothing.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch`: `__init__(self, spec_ids: Sequence[str], logger: Optional[Logger] = None) -> None`, attributes `spec_ids: List[str]` and `pattern: str`, `grouped(self, found: Sequence[Tuple[int, str]]) -> List[Tuple[int, List[str]]]`, `in_text(self, text: str) -> List[Tuple[int, List[str]]]` (the lines from 1 that hold an asked ID, with the IDs of each).\n- `hscaffold.module.spec.impact.plan.plan.PlanCitations`: `__init__(self, search: IdSearch, logger: Optional[Logger] = None) -> None`, `of_plan(self, path: str, text: str) -> Optional[List[SpecCitation]]`, `None` when the tasks cannot be read.\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str`, `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums.SpecCitationKind`: `FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`, whose values are the names in lower case.\n- The existing `hscaffold.module.ticket.flow.TicketFlow.TICKETS_FOLDER` (`docs/tickets`) and `hscaffold.module.ticket.plan.document.document.TicketPlanFile.FILE_NAME` (`PLAN.md`).",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "The spec impact flow: resolve, sort and print",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K08",
      "K09",
      "K10",
      "K11",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/spec/impact/impact.py"
    ],
    "brief": "Write `SpecImpact`, the flow behind `hscaffold spec impact`: read the pages, resolve the asked IDs, gather the citations of the two readers, sort them and print them as text or JSON.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (all flows but the import map of step 3), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md) (a withdrawn ID stays allocated), [E-F4-01](docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md), [S-F4-01](docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md) (the layout), [REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), [REQ-T09-07](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), [Performance](docs/specs/05-non-functional/performance.md). Rules: `AGENT.md` (File shape, Logging, Messages). Use the `exception-and-log-messages` skill for each `raise` and log call.\n\n- Follow `src/hscaffold/module/spec/check/check.py`, which has the same shape, and change nothing in it.\n- Find the closest IDs with `difflib.get_close_matches(spec_id, sorted(allocated), n=CLOSEST_MAX, cutoff=0.0)`, so that the same question always gets the same answer. The action of `SESpecIdUnknown` says to run the command again with an allocated ID.\n- Branch on `SpecImpactFormat` with `match`.\n- `json.dumps` keeps its default `ensure_ascii=True`, so that a terminal with another encoding never breaks the JSON.\n- The flow writes no file and asks nothing. The unknown ID is refused before the project is walked.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.impact.impact` (`src/hscaffold/module/spec/impact/impact.py`):\n- `class SpecImpact(SpecFlow)`, `SpecFlow` being the existing `hscaffold.module.spec.flow.SpecFlow`\n  - `COMMAND: ClassVar[str] = \"spec impact\"`\n  - `ORDER: ClassVar[Tuple[SpecCitationKind, ...]] = (PAGE, TICKET, TASK, TEST, FILE)`, the order of the kinds in the list.\n  - `CLOSEST_MAX: ClassVar[int] = 3`, the number of closest IDs named for an unknown one.\n  - `WIDTH_COLS_MIN: ClassVar[int] = 80`, the width under which a line goes below its path.\n  - attributes of `SpecFlow` (`root: Path`, `folder: str`, `console: TerminalConsole`, `roots`), and `warnings: List[str]` (what the last `citations` could not read), `logger: Logger`.\n  - `def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`\n  - `def read(self) -> SpecTree`: normalises the folder and reads every page, with no progress line. Raises `SESpecFolderInvalid`, `SESpecFolderMissing` (cause `Cannot list: {folder} does not exist, the folder of specs.folder.`, action `SpecCheck.MISSING_ACTION`) and `SESpecPageUnreadable`.\n  - `def allocated(self, tree: SpecTree) -> Set[str]`: the IDs the pages hold (`tree.by_id`) and those of every record `ids.md` below the folder (`SpecIdAllocator.recorded`), a withdrawn ID included. Raises `SESpecIdRecordUnreadable`.\n  - `def resolve(self, spec_ids: Sequence[str], allocated: Set[str]) -> List[str]`: the asked IDs stripped, in upper case, each once, in the order given. Raises `SESpecIdUnknown` when one or more are not allocated: its cause holds, for each in the order asked, `The ID {id} is not allocated. The closest IDs are {a}, {b}, {c}.`, or `The ID {id} is not allocated. No ID is allocated in {folder}.` when there is none.\n  - `def citations(self, tree: SpecTree, spec_ids: Sequence[str]) -> List[SpecCitation]`: those of `PageCitations.of_tree` and `ProjectCitations.of_project`, sorted by the place of the kind in `ORDER`, the path, the line, then the task. Sets `warnings`.\n  - `def write_report(self, spec_ids: Sequence[str], citations: Sequence[SpecCitation], output_format: SpecImpactFormat) -> None`\n    - `TEXT`: first one `console.line(LineKind.WARNING, ...)` per item of `warnings`. On a rich terminal only, a header `{icon} Impact of {ids joined by \", \"}  {count} citations`, the icon being `console.theme.command_icon(\"spec\")`. Then one line per citation, written with `console.write`: `{path}  line {line}  {kind}  {ids joined by \", \"}`, and for a task `{path}  line {line}  task  {ids joined by \", \"} in {task}`. When the width is known and under `WIDTH_COLS_MIN`, `{path}` alone, then the rest on the next line, indented by two spaces. With no citation, `Nothing cites {ids joined by \", \"}.`.\n    - `JSON`: one `console.write` of a JSON array, `[]` with no citation, whose objects are `citation.model_dump(mode=\"json\")`: the keys `kind`, `path`, `line`, `ids` and `task` (`null` but for a task). Nothing else goes to stdout: the warnings are only in the log.\n  - `def impact(self, spec_ids: Sequence[str], output_format: SpecImpactFormat = SpecImpactFormat.TEXT) -> ExitCode`: reads `harness.yaml` (`SpecFlow._spec_config`), reads the tree, resolves the IDs, finds the citations and writes the report. Always `ExitCode.SUCCESS` when it returns. Raises `SELifecycleConfigRefused`, `SESpecModuleOff`, and what `read`, `allocated` and `resolve` raise. It writes no file.\n\nPackage `hscaffold.module.spec.exception` gains `SESpecIdUnknown(SESpecError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2), raised as `SESpecIdUnknown(cause: str, action: str)`.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch(spec_ids: Sequence[str], logger: Optional[Logger] = None)`.\n- `hscaffold.module.spec.impact.page.page.PageCitations(root: Path, search: IdSearch, logger: Optional[Logger] = None)`, with `of_tree(self, tree: SpecTree) -> List[SpecCitation]`.\n- `hscaffold.module.spec.impact.project.project.ProjectCitations(root: Path, folder: str, search: IdSearch, plan: Optional[PlanCitations] = None, logger: Optional[Logger] = None)`, with `of_project(self) -> List[SpecCitation]` and `warnings: List[str]`, whose texts are `Cannot read {path}. Its citations are not listed.` or `Cannot read the tasks of {path}. Its lines are listed as the ticket's.`.\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str` (from the project root, with `/`), `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums`: `SpecCitationKind` (`FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`) and `SpecImpactFormat` (`JSON`, `TEXT`), whose values are the names in lower case.",
    "done_when": "`uv run pytest tests/module/spec/impact -n 2`, `uv run pytest tests/module/spec -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec` and `uv run mypy src/hscaffold/module/spec` pass.",
    "interface": "Module `hscaffold.module.spec.impact.impact` (`src/hscaffold/module/spec/impact/impact.py`):\n- `class SpecImpact(SpecFlow)`, `SpecFlow` being the existing `hscaffold.module.spec.flow.SpecFlow`\n  - `COMMAND: ClassVar[str] = \"spec impact\"`\n  - `ORDER: ClassVar[Tuple[SpecCitationKind, ...]] = (PAGE, TICKET, TASK, TEST, FILE)`, the order of the kinds in the list.\n  - `CLOSEST_MAX: ClassVar[int] = 3`, the number of closest IDs named for an unknown one.\n  - `WIDTH_COLS_MIN: ClassVar[int] = 80`, the width under which a line goes below its path.\n  - attributes of `SpecFlow` (`root: Path`, `folder: str`, `console: TerminalConsole`, `roots`), and `warnings: List[str]` (what the last `citations` could not read), `logger: Logger`.\n  - `def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`\n  - `def read(self) -> SpecTree`: normalises the folder and reads every page, with no progress line. Raises `SESpecFolderInvalid`, `SESpecFolderMissing` (cause `Cannot list: {folder} does not exist, the folder of specs.folder.`, action `SpecCheck.MISSING_ACTION`) and `SESpecPageUnreadable`.\n  - `def allocated(self, tree: SpecTree) -> Set[str]`: the IDs the pages hold (`tree.by_id`) and those of every record `ids.md` below the folder (`SpecIdAllocator.recorded`), a withdrawn ID included. Raises `SESpecIdRecordUnreadable`.\n  - `def resolve(self, spec_ids: Sequence[str], allocated: Set[str]) -> List[str]`: the asked IDs stripped, in upper case, each once, in the order given. Raises `SESpecIdUnknown` when one or more are not allocated: its cause holds, for each in the order asked, `The ID {id} is not allocated. The closest IDs are {a}, {b}, {c}.`, or `The ID {id} is not allocated. No ID is allocated in {folder}.` when there is none.\n  - `def citations(self, tree: SpecTree, spec_ids: Sequence[str]) -> List[SpecCitation]`: those of `PageCitations.of_tree` and `ProjectCitations.of_project`, sorted by the place of the kind in `ORDER`, the path, the line, then the task. Sets `warnings`.\n  - `def write_report(self, spec_ids: Sequence[str], citations: Sequence[SpecCitation], output_format: SpecImpactFormat) -> None`\n    - `TEXT`: first one `console.line(LineKind.WARNING, ...)` per item of `warnings`. On a rich terminal only, a header `{icon} Impact of {ids joined by \", \"}  {count} citations`, the icon being `console.theme.command_icon(\"spec\")`. Then one line per citation, written with `console.write`: `{path}  line {line}  {kind}  {ids joined by \", \"}`, and for a task `{path}  line {line}  task  {ids joined by \", \"} in {task}`. When the width is known and under `WIDTH_COLS_MIN`, `{path}` alone, then the rest on the next line, indented by two spaces. With no citation, `Nothing cites {ids joined by \", \"}.`.\n    - `JSON`: one `console.write` of a JSON array, `[]` with no citation, whose objects are `citation.model_dump(mode=\"json\")`: the keys `kind`, `path`, `line`, `ids` and `task` (`null` but for a task). Nothing else goes to stdout: the warnings are only in the log.\n  - `def impact(self, spec_ids: Sequence[str], output_format: SpecImpactFormat = SpecImpactFormat.TEXT) -> ExitCode`: reads `harness.yaml` (`SpecFlow._spec_config`), reads the tree, resolves the IDs, finds the citations and writes the report. Always `ExitCode.SUCCESS` when it returns. Raises `SELifecycleConfigRefused`, `SESpecModuleOff`, and what `read`, `allocated` and `resolve` raise. It writes no file.\n\nPackage `hscaffold.module.spec.exception` gains `SESpecIdUnknown(SESpecError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2), raised as `SESpecIdUnknown(cause: str, action: str)`.\n\nIt builds on:\n- `hscaffold.module.spec.impact.search.search.IdSearch(spec_ids: Sequence[str], logger: Optional[Logger] = None)`.\n- `hscaffold.module.spec.impact.page.page.PageCitations(root: Path, search: IdSearch, logger: Optional[Logger] = None)`, with `of_tree(self, tree: SpecTree) -> List[SpecCitation]`.\n- `hscaffold.module.spec.impact.project.project.ProjectCitations(root: Path, folder: str, search: IdSearch, plan: Optional[PlanCitations] = None, logger: Optional[Logger] = None)`, with `of_project(self) -> List[SpecCitation]` and `warnings: List[str]`, whose texts are `Cannot read {path}. Its citations are not listed.` or `Cannot read the tasks of {path}. Its lines are listed as the ticket's.`.\n- `hscaffold.model.module.spec.impact.citation.citation.SpecCitation`, a frozen Pydantic model: `kind: SpecCitationKind`, `path: str` (from the project root, with `/`), `line: int`, `ids: List[str]`, `task: Optional[str] = None`.\n- `hscaffold.model.module.spec.impact.enums`: `SpecCitationKind` (`FILE`, `PAGE`, `TASK`, `TEST`, `TICKET`) and `SpecImpactFormat` (`JSON`, `TEXT`), whose values are the names in lower case.",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "The spec impact command",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K14"
    ],
    "files": [
      "src/hscaffold/command/spec/impact.py",
      "src/hscaffold/command/spec/spec.py"
    ],
    "brief": "Write the command class of `hscaffold spec impact` and register it in the `spec` group.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) (commands and configuration), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [Repository layout](docs/specs/03-technical/repository-layout.md), [REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md). Rules: the first section of `AGENT.md`: a command class holds no logic (no branch, loop, `try`, `with` or comprehension), and Typer is imported only in `command/`.\n\n- Follow `src/hscaffold/command/rule/hook.py`, a command class of its own file with an enum option, and the `Notes:` of `SpecCommand.check` for the usage and the exit codes: 0 when the list is printed, an empty one included; 1 for a module that is off or a record of IDs that cannot be read; 2 for an ID that is not allocated, no usable `harness.yaml`, a folder that is missing or invalid, a page that is not UTF-8, or a usage error.\n- In `spec.py`, change only `SpecCommand.register` (one line after `check`, and its docstring: four sub-commands) and the import.\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.spec.impact` (`src/hscaffold/command/spec/impact.py`):\n- `class SpecImpactCommand(LifecycleCommand)`, the base being the existing `hscaffold.command.lifecycle.lifecycle.LifecycleCommand`\n  - `NAME: ClassVar[str] = \"impact\"`\n  - `HELP: ClassVar[str] = \"List every page, ticket, task, test and file that cites an ID.\"`\n  - `ID_HELP: ClassVar[str] = \"ID to look for, such as BR-F4-08. Repeat it for several.\"`\n  - `FORMAT_HELP: ClassVar[str] = \"Format of the list, text or json.\"`\n  - `FOLDER_HELP: ClassVar[str] = \"Folder of the specifications, docs/specs when omitted.\"`\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def callback(self) -> Callable[..., None]`: gives the bound `impact` method.\n  - `def impact(self, ctx: typer.Context, spec_ids: Annotated[List[str], typer.Argument(metavar=\"ID\", help=SpecImpactCommand.ID_HELP)], output_format: Annotated[SpecImpactFormat, typer.Option(\"--format\", help=SpecImpactCommand.FORMAT_HELP)] = SpecImpactFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecImpactCommand.FOLDER_HELP)] = None) -> None`: calls `SpecImpact(self._roots(), folder).impact(spec_ids, output_format)` and leaves with its exit code.\n  - `register(app)` is the inherited one.\n\n`hscaffold.command.spec.spec.SpecCommand.register` adds it to the `spec` group after `check`, with `SpecImpactCommand().register(group)`, so that the commands of the group are `init`, `new`, `check`, `impact`.\n\nIt builds on:\n- `hscaffold.module.spec.impact.impact.SpecImpact(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`, with `impact(self, spec_ids: Sequence[str], output_format: SpecImpactFormat = SpecImpactFormat.TEXT) -> ExitCode`. In plain mode it prints one line per citation, `{path}  line {line}  {kind}  {ids}`, the path from the project root, or `Nothing cites {ids}.`. With `JSON` it prints an array of objects with the keys `kind`, `path`, `line`, `ids` and `task`. It raises `hscaffold.module.spec.exception.SESpecIdUnknown` (exit code 2), whose cause holds `The ID {id} is not allocated. The closest IDs are {a}, {b}, {c}.`.\n- `hscaffold.model.module.spec.impact.enums.SpecImpactFormat`: `JSON = \"json\"`, `TEXT = \"text\"`.",
    "done_when": "`uv run pytest tests/command -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold/command` pass, and `uv run hscaffold spec impact --help` shows the help.",
    "interface": "Module `hscaffold.command.spec.impact` (`src/hscaffold/command/spec/impact.py`):\n- `class SpecImpactCommand(LifecycleCommand)`, the base being the existing `hscaffold.command.lifecycle.lifecycle.LifecycleCommand`\n  - `NAME: ClassVar[str] = \"impact\"`\n  - `HELP: ClassVar[str] = \"List every page, ticket, task, test and file that cites an ID.\"`\n  - `ID_HELP: ClassVar[str] = \"ID to look for, such as BR-F4-08. Repeat it for several.\"`\n  - `FORMAT_HELP: ClassVar[str] = \"Format of the list, text or json.\"`\n  - `FOLDER_HELP: ClassVar[str] = \"Folder of the specifications, docs/specs when omitted.\"`\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def callback(self) -> Callable[..., None]`: gives the bound `impact` method.\n  - `def impact(self, ctx: typer.Context, spec_ids: Annotated[List[str], typer.Argument(metavar=\"ID\", help=SpecImpactCommand.ID_HELP)], output_format: Annotated[SpecImpactFormat, typer.Option(\"--format\", help=SpecImpactCommand.FORMAT_HELP)] = SpecImpactFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecImpactCommand.FOLDER_HELP)] = None) -> None`: calls `SpecImpact(self._roots(), folder).impact(spec_ids, output_format)` and leaves with its exit code.\n  - `register(app)` is the inherited one.\n\n`hscaffold.command.spec.spec.SpecCommand.register` adds it to the `spec` group after `check`, with `SpecImpactCommand().register(group)`, so that the commands of the group are `init`, `new`, `check`, `impact`.\n\nIt builds on:\n- `hscaffold.module.spec.impact.impact.SpecImpact(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)`, with `impact(self, spec_ids: Sequence[str], output_format: SpecImpactFormat = SpecImpactFormat.TEXT) -> ExitCode`. In plain mode it prints one line per citation, `{path}  line {line}  {kind}  {ids}`, the path from the project root, or `Nothing cites {ids}.`. With `JSON` it prints an array of objects with the keys `kind`, `path`, `line`, `ids` and `task`. It raises `hscaffold.module.spec.exception.SESpecIdUnknown` (exit code 2), whose cause holds `The ID {id} is not allocated. The closest IDs are {a}, {b}, {c}.`.\n- `hscaffold.model.module.spec.impact.enums.SpecImpactFormat`: `JSON = \"json\"`, `TEXT = \"text\"`.",
    "wave": 6
  },
  {
    "id": "K17",
    "title": "README of the specifications module",
    "agent": "doc-writer",
    "depends_on": [
      "K14"
    ],
    "files": [
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/module/spec/.graphify/"
    ],
    "brief": "Update the README of the specifications module with the `spec impact` flow, and redraw its graph.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md), [BR-F4-01](docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [E-F4-02](docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md). Rules: `docs/harness/rules/tkt-29.md`, the `readme` skill (`.claude/skills/readme/`), `AGENT.md` (READMEs, Formatting and prose: British English, no em dash).\n\nRead the code in `src/hscaffold/module/spec/impact/` first and write only what it does. Add:\n- the status of T3.35, the row of UC-F4-10 in the delivery table, and `spec impact` wherever the overview lists the commands and the flows;\n- in the business logic: the command only reads, a withdrawn ID stays allocated, and an ID nobody allocated is refused with the closest ones;\n- a section \"The impact flow\" with a Mermaid diagram and its steps: read the pages, resolve the IDs, the citations of the pages (`PageCitations`), of the plan tasks (`PlanCitations`) and of the other files (`ProjectCitations`), sort, print. Say what is no citation (the page of the ID, breadcrumbs, footers, the Contents of a README, code in a page), how a file is told a ticket, a test or a file, what is never read, and what a warning means;\n- `SpecImpact`, `IdSearch`, `PageCitations`, `PlanCitations` and `ProjectCitations` in the table of the classes, `SESpecIdUnknown` (exit code 2) in the table of errors, `impact/` in the structure, and the command with `--format` and `--folder`, an example of its output and its exit codes in the usage.\n\nThen redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec` and update the sentence on its most connected nodes. Links are relative to the README. Keep what T5.28 wrote on `app.yaml` and the templates.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` prints nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K18",
    "title": "README of the command line",
    "agent": "doc-writer",
    "depends_on": [
      "K15"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update the README of the command line with `hscaffold spec impact`, and redraw its graph.\n\nSpecifications: [UC-F4-10](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md), [BR-F4-02](docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [Repository layout](docs/specs/03-technical/repository-layout.md). Rules: `docs/harness/rules/tkt-29.md`, the `readme` skill (`.claude/skills/readme/`), `AGENT.md` (READMEs, Formatting and prose: British English, no em dash).\n\nRead `src/hscaffold/command/spec/impact.py` and `src/hscaffold/command/spec/spec.py` first and write only what they do. Update: the status note, the UC-F4-10 row of the delivery table, the node of the command in the Mermaid diagram, the `spec` step (four sub-commands, with the arguments, the options and the exit codes 0, 1 and 2 of `impact`), the table of the classes (`SpecImpactCommand`), the structure (`spec/impact.py`), the usage with an example of one ID, of two IDs and of `--format json`, and the related documentation. The name of the command and its options are Proposed in UC-F4-10: say so.\n\nThen redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command` and update the sentence on its most connected nodes. Links are relative to the README. Keep what T5.07 wrote on `ticket run`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
