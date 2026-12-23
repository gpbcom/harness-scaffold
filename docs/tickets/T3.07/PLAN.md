# 🎫 T3.07: Specification checks: sections, IDs, links, navigation

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F4-03](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)
- [📏 BR-F4-07](../../specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)
- [📜 D29](../../specs/06-decisions/product/d29-flowcharts-are-mandatory.md)
- [🖥️ S-F4-01](../../specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md)
- [📏 BR-F4-01 One page per item, with its ID](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
- [📏 BR-F4-02 IDs never change and are never reused](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)
- [📏 BR-F4-03 A page keeps its template's sections, in order, none blank](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)
- [🗃️ E-F4-01 Specification page](../../specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md)
- [🗃️ E-F4-02 Specification ID](../../specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T3.07 delivers `hscaffold spec check [--folder <path>]`, the structural checks of UC-F4-03: sections, IDs, links, navigation and flowcharts. It prints the report of S-F4-01 and exits 0, 1 or 2. The command only reads, and makes no network call.

The plan has 20 tasks.

Wave 1 has eight test-writer tasks: the finding model; the document, the tree and the base of the checks; sections with flowcharts; IDs; links with navigation; the report; the flow, with every acceptance criterion and the speed budget; the command.

Then come:
- the `SpecFinding` model and its enum `SpecCheckName` (D37);
- two new errors with exit code 2, `SESpecFolderMissing` and `SESpecPageUnreadable`;
- `SpecFlow`, the shared base of the three specification flows, so that the folder and module checks are not copied a third time;
- `SpecDocument` (one parsed page), `SpecTree` (the folder and its IDs) and `StructuralCheck` (the base of the checks);
- the five checks in `module/spec/check/structure/`, in three parallel tasks, with the report beside them;
- the `SpecCheck` flow, then the command class, which holds no logic;
- the first run on this repository's own `docs/specs/`, whose findings are listed in a file that a test reads;
- the READMEs and graphs of `module/spec`, `model/spec` and `command`.

No task touches a file another open ticket holds. `structure/` holds exactly five Python files, the limit, and its base class is one folder up for that reason.

## 🧐 Assumptions

- The command name `hscaffold spec check` and its exit codes (0, 1, 2) are Proposed in UC-F4-03 and the roadmap row; the ticket takes them as written there, to be confirmed by the owner.
- The options `--path`, `--changed --base`, `--format json` and `--summary`, and `specs.checks`, are Proposed alternatives in UC-F4-03 and not in the roadmap row; the most conservative option is taken: they are not delivered unless the plan flags them for the reviewer.
- The 10 second budget for 1,000 pages is Proposed (NFR-PERF-03).
- The ticket graph gives T3.07 no prerequisite, so templates and page creation of T3.05 and T3.06 are taken as already merged on `develop`.
- The command name `hscaffold spec check`, its exit codes (0, 1, 2) and the 10 second budget are Proposed in UC-F4-03, S-F4-01 and NFR-PERF-03. They are taken as written, to be confirmed by the owner.
- `--path`, `--changed --base`, `--format json`, `--summary` and `specs.checks` are Proposed and not delivered, as TICKET.md states. Criterion 8 of UC-F4-03 (JSON output) is therefore not met by this ticket.
- `--folder` is added, although no page names it for this command: `HarnessConfig` has no `specs.folder` key, and `spec init` and `spec new` already take `--folder` with the default `docs/specs`. Without it, a project created in another folder could not be checked. The error for a missing folder still names `specs.folder`. For the reviewer.
- The command needs a `harness.yaml` with `modules.specs` true, like `spec init` and `spec new`. This repository has none, so `hscaffold spec check` itself cannot run here yet: its own `docs/specs/` is checked by a test that gives the flow a minimal configuration.
- Findings on this repository's `docs/specs/` are all listed and none fixed, because the harness makes `docs/specs/` read-only for agents, while TICKET.md allows either. The list is `tests/module/spec/check/repository/known-findings.yaml`. A later change of `docs/specs/` that adds an unlisted finding fails that test. For the owner to confirm.
- The number of findings on `docs/specs/` is not known at planning time, since the planner cannot run code. A finding that turns out to be a fault of a check goes back to that check's task.
- BR-F4-01 is read literally: every page but a README needs an ID in its file name. The vision, roadmap, non-functional and layout pages of this repository have none, so each gives one finding and is listed. For the reviewer.
- An ID or a link inside a code fence, inline code or an HTML comment is an example, not a citation. UC-F4-03 itself writes `BR-F9-99` in inline code as an ID no page holds. The consequence is that a wrong ID written in inline code is not reported.
- Personas (`U<nn>`) are a kind of E-F4-02 that `kinds.yaml` of `spec new` does not hold. The check reads them from a small catalogue of its own, so `spec new` keeps its nine kinds. `NFR` has no shipped template and no page with such an ID, so `NFR-PERF-03` is not read as a citation.
- READMEs are checked for their links, the IDs they cite and their Contents, not for a breadcrumb or a footer: the README skeletons that `spec init` writes have no breadcrumb, and a folder just created must pass.
- `_templates/` and the `ids.md` records of T3.06 are not pages and are left out.
- The title and the status line are checked as navigation, as the Exceptions of BR-F4-03 state, although step 6 of UC-F4-03 names only the breadcrumb, the footer and the Contents.
- A page is in the Contents when that section of its folder README links it. The ID column is not compared, because some READMEs of this repository leave it empty.
- A section that is not in the template is refused, the Proposed reading of BR-F4-03. A flowchart must start `flowchart TD` or `flowchart LR`, as BR-F4-07 states, so `flowchart TB` is refused.
- S-F4-01 asks both that a plain line starts with the word `FAIL` and that icons become ASCII markers. The plain line starts with `FAIL`, with no `[x]` before it, like the example the page gives for the gate. With no terminal only the findings print, with no header and no summary.
- Anchors follow GitHub's rule, since the specifications are read there. The anchors of the MkDocs site may differ.
- `SpecFlow` is extracted from `SpecFolder` and `SpecPageCreation`, which hold the same folder and module checks twice, so that they are not copied a third time (AGENT.md, similar logic is written once). This changes two files of T3.05 and T3.06 with no change of behaviour, and goes beyond the folders TICKET.md lists. For the reviewer.
- Following D37, the model `SpecFinding` goes in `src/hscaffold/model/spec/check/`, also beyond the folders TICKET.md lists, as T3.06 did.
- The speed test fails above 15 seconds for 1,000 pages: the Proposed target of 10 seconds plus the 50 percent that the Measure of NFR-PERF allows before a failure.
- The main checkout holds uncommitted changes that no open ticket of the planner facts owns, in `src/hscaffold/model/spec/.graphify/graph.svg` and `src/hscaffold/model/spec/page/request.py`. No task edits `request.py`, but K20 redraws that graph: settle those changes before the ticket is integrated.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K11](#k11) | 3 of 3 |
| 3 | [K12](#k12) | 1 of 1 |
| 4 | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | 4 of 4 |
| 5 | [K17](#k17) | 1 of 1 |
| 6 | [K18](#k18), [K19](#k19) | 2 of 2 |
| 7 | [K20](#k20) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the specification finding model and the check names | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the parsed document, the specification tree and the base of the checks | 🧪 test-writer | none | [K10](#k10), [K12](#k12) |
| 1 | [K03](#k03) Tests of the sections check and the flowcharts check | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K04](#k04) Tests of the IDs check | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K05](#k05) Tests of the links check and the navigation check | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K06](#k06) Tests of the specification check report | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K07](#k07) Tests of the check flow, one per acceptance criterion, its shared base and its speed | 🧪 test-writer | none | [K10](#k10), [K11](#k11), [K17](#k17) |
| 1 | [K08](#k08) Tests of the hscaffold spec check command | 🧪 test-writer | none | [K18](#k18) |
| 2 | [K09](#k09) The specification finding model and the check names | 🐍 implementer | [K01](#k01) | [K12](#k12), [K16](#k16), [K20](#k20) |
| 2 | [K10](#k10) Errors of the check in the SESpecError family | 🐍 implementer | [K02](#k02), [K07](#k07) | [K12](#k12), [K17](#k17), [K20](#k20) |
| 2 | [K11](#k11) The shared base of the specification flows | 🐍 implementer | [K07](#k07) | [K17](#k17), [K20](#k20) |
| 3 | [K12](#k12) The parsed document, the specification tree and the base of the checks | 🐍 implementer | [K02](#k02), [K09](#k09), [K10](#k10) | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K20](#k20) |
| 4 | [K13](#k13) The sections check and the flowcharts check | 🐍 implementer | [K03](#k03), [K12](#k12) | [K17](#k17), [K20](#k20) |
| 4 | [K14](#k14) The IDs check | 🐍 implementer | [K04](#k04), [K12](#k12) | [K17](#k17), [K20](#k20) |
| 4 | [K15](#k15) The links check and the navigation check | 🐍 implementer | [K05](#k05), [K12](#k12) | [K17](#k17), [K20](#k20) |
| 4 | [K16](#k16) The specification check report | 🐍 implementer | [K06](#k06), [K09](#k09), [K12](#k12) | [K17](#k17), [K20](#k20) |
| 5 | [K17](#k17) The check flow behind hscaffold spec check | 🐍 implementer | [K07](#k07), [K10](#k10), [K11](#k11), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | [K18](#k18), [K19](#k19), [K20](#k20) |
| 6 | [K18](#k18) The command class of hscaffold spec check, registered in the spec group | 🐍 implementer | [K08](#k08), [K17](#k17) | [K20](#k20) |
| 6 | [K19](#k19) First run on this repository's own specifications, every finding listed | 🐍 implementer | [K17](#k17) | [K20](#k20) |
| 7 | [K20](#k20) READMEs of the spec module, the spec models and the command folder | 📝 doc-writer | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the specification finding model and the check names"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the parsed document, the specification tree and the base of the checks"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the sections check and the flowcharts check"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the IDs check"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the links check and the navigation check"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the specification check report"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the check flow, one per acceptance criterion, its shared base and its speed"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the hscaffold spec check command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The specification finding model and the check names"]:::implementer
    K10["K10 · 🐍 implementer<br/>Errors of the check in the SESpecError family"]:::implementer
    K11["K11 · 🐍 implementer<br/>The shared base of the specification flows"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K12["K12 · 🐍 implementer<br/>The parsed document, the specification tree and the base of the checks"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The sections check and the flowcharts check"]:::implementer
    K14["K14 · 🐍 implementer<br/>The IDs check"]:::implementer
    K15["K15 · 🐍 implementer<br/>The links check and the navigation check"]:::implementer
    K16["K16 · 🐍 implementer<br/>The specification check report"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 🐍 implementer<br/>The check flow behind hscaffold spec check"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K18["K18 · 🐍 implementer<br/>The command class of hscaffold spec check, registered in the spec group"]:::implementer
    K19["K19 · 🐍 implementer<br/>First run on this repository's own specifications, every finding listed"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K20["K20 · 📝 doc-writer<br/>READMEs of the spec module, the spec models and the command folder"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K07 --> K10
  K07 --> K11
  K02 --> K12
  K09 --> K12
  K10 --> K12
  K03 --> K13
  K12 --> K13
  K04 --> K14
  K12 --> K14
  K05 --> K15
  K12 --> K15
  K06 --> K16
  K09 --> K16
  K12 --> K16
  K07 --> K17
  K10 --> K17
  K11 --> K17
  K13 --> K17
  K14 --> K17
  K15 --> K17
  K16 --> K17
  K08 --> K18
  K17 --> K18
  K17 --> K19
  K09 --> K20
  K10 --> K20
  K11 --> K20
  K12 --> K20
  K13 --> K20
  K14 --> K20
  K15 --> K20
  K16 --> K20
  K17 --> K20
  K18 --> K20
  K19 --> K20
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the specification finding model and the check names

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/spec/check/test_enums.py`
- `tests/model/spec/check/finding/test_finding.py`

**Done when:** Both files exist and `uv run ruff check tests/model/spec/check` passes. `uv run pytest tests/model/spec/check -n 2` fails only because `hscaffold.model.spec.check` does not exist yet.

**Brief:**

Write the tests, before the code, of the model `SpecFinding` and of the enum `SpecCheckName`, exactly on the pinned interface.

Specifications applied:
- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: a finding has a page, a line, a check and a message, and the check names are a fixed set.
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`.
- D37, `docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md`.

Follow AGENT.md, "Tests": no `__init__.py`, no `unittest.mock`, and the specific exception asserted. `test_enums.py` has one `TestEnums` class. `test_finding.py` has one `TestSpecFinding` class with `test_defaults` (no field has a default, so a missing field is refused), `test_full_valid_construction`, `test_none_becomes_the_default` (here `None` is refused by each field's own exception, since none has a default), `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Use `tests/model/spec/page/test_request.py` as the model of style.

Cover: line 0, a negative line, a `bool` and a text line; an empty page, a page with a backslash, an absolute page and one with a `..` segment; a message that is empty or has several lines; an unknown check; a check given as its value or as the enum member.

Interface (the tests and the code meet on it): Package `hscaffold.model.spec.check`.

1. `src/hscaffold/model/spec/check/enums.py`
   - `@unique class SpecCheckName(StrEnum)`: `FLOWCHARTS = "flowcharts"`, `IDS = "ids"`, `LINKS = "links"`, `NAVIGATION = "navigation"`, `SECTIONS = "sections"`.

2. `src/hscaffold/model/spec/check/finding/finding.py`
   - `class SpecFinding(BaseModel)`, with `model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)`.
   - `LINE_MIN: ClassVar[int] = 1`.
   - `page: str`: the path relative to the specifications folder, with `/`. Stripped. Refused when it is no string, is empty, holds a backslash, starts with `/` or a drive letter, or has an empty, `.` or `..` segment.
   - `line: int`: at least `LINE_MIN`. A `bool` is refused.
   - `check: SpecCheckName`: the member or its value.
   - `message: str`: stripped, not empty, on one line.
   - No field has a default. Validators are `validate_page`, `validate_line`, `validate_check` and `validate_message`, all `mode="before"`.

3. `src/hscaffold/model/spec/check/finding/exception/spec_finding_exceptions.py`, re-exported by `hscaffold.model.spec.check.finding.exception` in a sorted `__all__`
   - `SEInvalidSpecFindingException(SEInvalidModelException)`, then its subclasses `SESpecFindingInvalidCheck`, `SESpecFindingInvalidLine`, `SESpecFindingInvalidMessage`, `SESpecFindingInvalidPage`, each raised with `(cause: str, action: str)`.

### <a id="k02"></a>K02: Tests of the parsed document, the specification tree and the base of the checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/check/document/test_document.py`
- `tests/module/spec/check/tree/test_tree.py`
- `tests/module/spec/check/test_base.py`

**Done when:** The three files exist and `uv run ruff check tests/module/spec/check` passes on them. `uv run pytest tests/module/spec/check/document tests/module/spec/check/tree tests/module/spec/check/test_base.py -n 2` fails only because `hscaffold.module.spec.check` does not exist yet.

**Brief:**

Write the tests, before the code, of `SpecDocument` (one parsed Markdown page), `SpecTree` (every page of the folder, with its ID and kind) and `StructuralCheck` (the abstract base of the checks), exactly on the pinned interface.

Specifications applied:
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, steps 2 to 6.
- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`: the parts of a page.
- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`: the form of an ID.
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`: a README is not an item.

Cover for the document: headings, links and IDs inside code fences, inline code and HTML comments are ignored, while line numbers stay right after a multi-line fence; a link whose text spans two lines; a target with a title, in angle brackets or with parentheses; a reference definition; section bodies, the last one stopping before the footer; a page without footer or breadcrumb; GitHub anchors of headings with an icon, a link, inline code and a repeated title; an explicit `<a id="s10">`; mermaid blocks, including one that is empty or holds only comments.

Cover for the tree: the files left out (`_templates/`, `ids.md`, hidden folders, files that are not `.md`); sorted paths; IDs `UC-F4-03`, `REQ-T01-03`, `D29`, `Q1` and `U02` from file names; a name with no ID; an owned name of an unknown kind; two holders of one ID; the kinds, the persona kind included; the citation pattern against `T3.07`, `S10`, `E3.2`, `U2` and `Q1.2`, which are no IDs; a file that is not UTF-8.

Cover for the base, through a small concrete subclass: a finding carries the check's name and the document's relative path.

Build the pages in `tmp_path`. Follow AGENT.md, "Tests": one `Test<Subject>` class per file, real files, no mocks.

Interface (the tests and the code meet on it): Every class takes `logger: Optional[Logger] = None` as its last argument.

1. `src/hscaffold/module/spec/check/document/document.py`
   `class SpecDocument`: `__init__(self, path: Path, relative: str, text: str, logger: Optional[Logger] = None) -> None`.
   - Attributes: `path`, `relative` (relative to the specifications folder, with `/`), `lines: List[str]` (without endings), `masked: str` (the text with code fences, inline code and HTML comments replaced by spaces, line breaks and length kept).
   - ClassVars: `README = "README.md"`, `CONTENTS = "## Contents"`.
   - Every line number starts at 1.
   - `@property is_readme -> bool`: the file name is `README`.
   - `@property title_line -> int`: the line of the first `# ` heading, 1 when there is none.
   - `title(self) -> Optional[str]`: the text of that heading without `# `, stripped.
   - `headings(self) -> List[Tuple[int, int, str]]`: line, level and text of each heading outside code.
   - `sections(self) -> List[Tuple[int, str, str]]`: for each level-two heading, its line, the heading as written and right-stripped (`## Why`), and its raw body up to the next heading of level one or two, or up to the footer.
   - `links(self) -> List[Tuple[int, str]]`: line and target as written (no title, no angle brackets) of every inline link, image and reference definition outside code. Footnotes are left out.
   - `matches(self, pattern: str) -> List[Tuple[int, str]]`: line and whole text of each match of a pattern in `masked`.
   - `anchors(self) -> Set[str]`: GitHub's anchor of each heading, plus the `id` and `name` of HTML anchors. GitHub's anchor: links become their label, backticks go, lower case, every character that is no letter, digit, `_`, space or `-` goes (icons and U+FE0F included), each space becomes `-` with no stripping, and a repeated one gets `-1`, `-2`. `# 📏 BR-F4-01 One` gives `-br-f4-01-one`.
   - `diagrams(self, heading: str) -> List[List[str]]`: for each &#96;&#96;&#96;&#96; &#96;&#96;&#96;mermaid &#96;&#96;&#96;&#96; block of that section, its stripped lines, blank ones and those starting `%%` left out.
   - `breadcrumb(self) -> Optional[str]`: the first non-blank line, when it comes before the title, holds ` › ` and at least one link; else `None`.
   - `footer(self) -> Optional[str]`: the last non-blank line, when the non-blank line before it is `---` and it holds `⬆️`; else `None`.

2. `src/hscaffold/module/spec/check/tree/tree.py`
   `class SpecTree`: `__init__(self, folder: Path, kinds: Optional[List[SpecKind]] = None, logger: Optional[Logger] = None) -> None`.
   - Attributes: `folder`, `kinds` (by default the kinds of `SpecKindCatalog()` followed by those of the `kinds.yaml` beside this file, which holds the persona kind `u`), `documents: List[SpecDocument]`, empty at first.
   - `paths(self) -> List[Path]`: every `.md` file below the folder, sorted by relative path with `/`, but those below `_templates/`, those named `ids.md` and those below a folder whose name starts with a dot.
   - `add(self, path: Path) -> SpecDocument`: reads one UTF-8 file and adds it. Raises `SESpecPageUnreadable` (of `hscaffold.module.spec.exception`, exit code 2) when it cannot be read.
   - `pages(self) -> List[SpecDocument]`: the documents that are no README.
   - `readmes(self) -> List[SpecDocument]`: the others.
   - `id_of(self, document: SpecDocument) -> Optional[str]`: the ID that starts the file name, in upper case: `uc-f4-03-x.md` gives `UC-F4-03`, `d29-x.md` gives `D29`. The owned form `<letters>-<f or t><digits>-<digits>` is read for any prefix, the form `<letters><digits>` only for the prefix of a kind with no owner. `None` otherwise, and for a README.
   - `kind_of(self, document: SpecDocument) -> Optional[SpecKind]`: the kind of that ID, `None` when there is no ID or no such kind.
   - `holders(self, spec_id: str) -> List[SpecDocument]`: the pages whose `id_of` is that text.
   - `citation_pattern(self) -> str`: the pattern of an ID in a text, upper case only, built from `kinds`: `<PREFIX>-F<digits>-<n>` or `<PREFIX>-T<digits>-<n>` for a kind with an owner, `<PREFIX><n>` for one without, `<n>` having at least the kind's `digits`. No letter, digit, `_` or `-` touches it, and it is not followed by a dot and a digit.
   - `document(self, path: Path) -> Optional[SpecDocument]`: the document of a path, compared once resolved.

3. `src/hscaffold/module/spec/check/base.py`
   `class StructuralCheck(ABC)`: `NAME: ClassVar[SpecCheckName]`; `__init__(self, logger: Optional[Logger] = None) -> None`.
   - `_finding(self, document: SpecDocument, line: int, message: str) -> SpecFinding`, with `page=document.relative` and `check=self.NAME`.
   - `@abstractmethod check(self, tree: SpecTree) -> List[SpecFinding]`.

Used: `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`, `SpecKind` of `hscaffold.model.spec.kind.kind`, `SpecKindCatalog(folder: Optional[Path] = None).kinds()` of `hscaffold.module.spec.page.kind.catalog`.

### <a id="k03"></a>K03: Tests of the sections check and the flowcharts check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/check/structure/test_section.py`
- `tests/module/spec/check/structure/test_flowchart.py`

**Done when:** Both files exist and `uv run ruff check tests/module/spec/check/structure/test_section.py tests/module/spec/check/structure/test_flowchart.py` passes. `uv run pytest` on them fails only because `hscaffold.module.spec.check` does not exist yet.

**Brief:**

Write the tests, before the code, of `SpecSectionCheck` and `SpecFlowchartCheck`, exactly on the pinned interface, the messages included.

Specifications applied:
- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`: one test per row of its examples.
- BR-F4-07, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md`: one test per row of its examples that a check can judge.
- D29, `docs/specs/06-decisions/product/d29-flowcharts-are-mandatory.md`.
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, steps 3 and 7, error flows 3a and 7a, criteria 2 and 6.

Cover for the sections: a clean page; a blank section, named with the line of its heading; a section holding only an HTML comment or only a sub-heading, which is blank; a section holding only a code block, which is not; a missing, a repeated, an added and a misplaced section; `None` with a reason; a page whose kind has no template, reported once; a README and a page with no ID, which are skipped.

Cover for the flowcharts: a clean use case and a clean flow; each diagram absent; an empty block and one holding only its keyword; `graph TD` and `flowchart TB`, both refused; `flowchart LR`, accepted; a section with no heading; a business rule with no diagram, which is fine.

Build the pages in `tmp_path` with one small private helper per test class that writes the files and returns the filled `SpecTree`. Assert page, line, check and message. No mocks, one `Test<Subject>` class per file.

Interface (the tests and the code meet on it): Both classes subclass `StructuralCheck` of `hscaffold.module.spec.check.base` and have `check(self, tree: SpecTree) -> List[SpecFinding]`. They judge `tree.pages()` only, and give one finding per breach, in page then line order.

1. `src/hscaffold/module/spec/check/structure/section.py`
   `class SpecSectionCheck(StructuralCheck)`: `NAME = SpecCheckName.SECTIONS`; `__init__(self, templates: Dict[str, List[str]], logger: Optional[Logger] = None) -> None`. `templates` gives, per kind code (`uc`), the level-two headings of its template in order (`## Summary`).
   - A page with no ID is skipped: the IDs check reports it.
   - ID but no kind, or a kind with no entry in `templates`: one finding at `title_line`, `No template for its kind NFR. Add one, or rename the page.` with the letters that start the ID.
   - Blank, at the heading: `"## Why" is blank. Write it, or "None" with a reason.` A body is blank when only blank lines, HTML comments and headings are left.
   - Missing, at `title_line`: `"## Why" is missing. Add it in the order of the template.`
   - Repeated, at each later heading: `"## Why" appears twice. Keep one.`
   - Not in the template, at the heading: `"## Notes" is not in the template. Remove it, or add it to the template.`
   - Misplaced, at the heading: `"## Preconditions" is out of order. Put it before "## Main flow".` It is reported for a heading that follows one the template puts after it, and names the first such heading of the page.

2. `src/hscaffold/module/spec/check/structure/flowchart.py`
   `class SpecFlowchartCheck(StructuralCheck)`: `NAME = SpecCheckName.FLOWCHARTS`; `KINDS: ClassVar[Tuple[str, ...]] = ("uc", "fl")`; `FLOWCHART = "## Flowchart"`; `SEQUENCE = "## Sequence diagram"`; `__init__(self, logger: Optional[Logger] = None) -> None`.
   - The line is the section's heading, or `title_line` when the page has no such section.
   - `No mermaid flowchart under "## Flowchart". Every use case and every flow needs one, starting "flowchart TD" or "flowchart LR".` unless one block of the section starts with one of the two and has at least one more line.
   - `No mermaid sequenceDiagram under "## Sequence diagram". Every use case and every flow needs one.` unless one block of the section starts with `sequenceDiagram` and has at least one more line.

Used:
- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `kind_of(document) -> Optional[SpecKind]`.
- `SpecDocument` of `hscaffold.module.spec.check.document.document`: `relative`, `title_line`, `sections() -> List[Tuple[int, str, str]]` (line, heading, body), `diagrams(heading: str) -> List[List[str]]` (per mermaid block, its stripped lines without blanks and `%%` comments).
- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.

### <a id="k04"></a>K04: Tests of the IDs check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/check/structure/test_id.py`

**Done when:** The file exists and `uv run ruff check tests/module/spec/check/structure/test_id.py` passes. `uv run pytest tests/module/spec/check/structure/test_id.py` fails only because `hscaffold.module.spec.check` does not exist yet.

**Brief:**

Write the tests, before the code, of `SpecIdCheck`, exactly on the pinned interface, the messages included.

Specifications applied:
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`: one page per item, a page with no ID fails, two items in one page fail, a README has no ID.
- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`: two pages with one ID fail.
- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`: the form of an ID, its folder, and a cited ID that resolves to no page.
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, step 4, criteria 3 and 4.

Cover: a clean tree with a functional page, a technical page, a decision in a sub-folder of its section, a question and a persona; a duplicate, reported on both files; an unresolved citation in a page and in a README, with its line and the ID as written; the same unresolved ID twice on one line (one finding) and on two lines (two findings); an ID in inline code or in a fence, which is no citation; a page with no ID; a title that holds another ID; a second `# ` heading with an ID; a page in the folder of another owner or of another kind; a number with too few digits; a page of an unknown kind, judged only for its title and for duplicates.

Build the pages in `tmp_path` with one small private helper that writes the files and returns the filled `SpecTree`. Assert page, line, check and message. No mocks, one `TestSpecIdCheck` class.

Interface (the tests and the code meet on it): `src/hscaffold/module/spec/check/structure/id.py`
`class SpecIdCheck(StructuralCheck)`, on `StructuralCheck` of `hscaffold.module.spec.check.base`: `NAME = SpecCheckName.IDS`; `__init__(self, logger: Optional[Logger] = None) -> None`; `check(self, tree: SpecTree) -> List[SpecFinding]`.

For each page of `tree.pages()`, at `title_line` unless said otherwise:
- no ID: `No ID in the file name. Start it with the ID of the page.` Nothing but its citations is then judged;
- the ID does not match `tree.citation_pattern()`, for a known kind: `The ID BR-F4-1 does not have the form of its kind.`;
- the title exists and does not hold the ID: `The title does not hold BR-F4-01, the ID of the file name.` A page with no title is left to the navigation check;
- each later `# ` heading that holds an ID, at its line: `A second item, BR-F4-02, is in this page. Give it a page of its own.`;
- the page of a known kind is in the wrong folder: `BR-F4-01 is not in the folder of its kind and owner. Move it to 02-functional/f04-*/business-rules.` The right folder is `kind.section`, then for a kind with an owner a folder starting with the owner's letter in lower case, its number on two digits and a dash, then `kind.folder`. Deeper sub-folders are accepted. For a kind with no owner the message names `kind.section`;
- other pages hold the same ID: `BR-F4-01 is also the ID of <relative paths of the others, joined with a comma and a space>. Give one of them a new ID.`, on every holder.

For every document, READMEs included: each ID that `document.matches(tree.citation_pattern())` gives and that `tree.holders` finds nowhere, once per line and ID: `BR-F9-99 resolves to no page.`

Used:
- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `documents: List[SpecDocument]`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `kind_of(document) -> Optional[SpecKind]`, `holders(spec_id: str) -> List[SpecDocument]`, `citation_pattern() -> str`. Its default kinds are `uc`, `fl`, `br`, `e`, `s`, `req`, `i`, `d`, `q`, and `u` (prefix `U`, section `01-users/personas`, no owner, two digits).
- `SpecDocument` of `hscaffold.module.spec.check.document.document`: `relative`, `title_line`, `title() -> Optional[str]`, `headings() -> List[Tuple[int, int, str]]` (line, level, text), `matches(pattern: str) -> List[Tuple[int, str]]`, which ignores code and HTML comments.
- `SpecKind` of `hscaffold.model.spec.kind.kind`: `prefix`, `section`, `folder`, `owner: SpecOwnerKind`, `digits`.
- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.

### <a id="k05"></a>K05: Tests of the links check and the navigation check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/check/structure/test_link.py`
- `tests/module/spec/check/structure/test_navigation.py`

**Done when:** Both files exist and `uv run ruff check tests/module/spec/check/structure/test_link.py tests/module/spec/check/structure/test_navigation.py` passes. `uv run pytest` on them fails only because `hscaffold.module.spec.check` does not exist yet.

**Brief:**

Write the tests, before the code, of `SpecLinkCheck` and `SpecNavigationCheck`, exactly on the pinned interface, the messages included.

Specifications applied:
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, steps 5 and 6, error flow 5a, criteria 5 and 7.
- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`: breadcrumb, footer, status and Contents row.
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.
- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`, Exceptions: title, status line, breadcrumb and footer are checked as navigation.

Cover for the links: a missing file and a missing anchor, both reported with their lines; an anchor of the same page; an explicit HTML anchor; a link to a folder, to an image and to a file outside the specifications folder; an anchor of a Markdown file outside the tree; an anchor on a file that is not Markdown, not judged; a percent-encoded target; an anchor written with U+FE0F; `https:`, `mailto:`, `//host` and `/absolute` targets, left alone; a link in code, left alone; a broken link in a README.

Remote links are never fetched: prove it with a local HTTP server on 127.0.0.1 that counts its requests, linked from a page, and assert that it got none.

Cover for the navigation: a clean page; each missing part on its own, with its line; a README with no breadcrumb and no footer, which is fine; a page absent from the Contents, reported on the README at the line of `## Contents`; a page linked in the README but outside its Contents, reported; a README with no Contents, reported at line 1; a page with no ID, named by its file name; a folder with no README, reported on the page.

Build the pages in `tmp_path` with one small private helper per test class that writes the files and returns the filled `SpecTree`. Assert page, line, check and message. No mocks, one `Test<Subject>` class per file.

Interface (the tests and the code meet on it): Both classes subclass `StructuralCheck` of `hscaffold.module.spec.check.base`, with `__init__(self, logger: Optional[Logger] = None) -> None` and `check(self, tree: SpecTree) -> List[SpecFinding]`.

1. `src/hscaffold/module/spec/check/structure/link.py`
   `class SpecLinkCheck(StructuralCheck)`: `NAME = SpecCheckName.LINKS`.
   - Judges the links of every document of `tree.documents`, READMEs included, at the line of the link.
   - A target with a scheme (`https:`, `mailto:`), or starting with `/`, is left alone. Nothing is ever fetched.
   - The path is percent-decoded and resolved from the folder of the document. Any file or folder that exists is accepted, inside the specifications folder or not. Otherwise: `<target as written> does not exist.`
   - An anchor is judged on the page itself (`#x`) and on a `.md` file. It is percent-decoded, loses U+FE0F and must be in `SpecDocument.anchors()`. A `.md` file outside the tree is read once as a `SpecDocument`, and one that cannot be read counts as having no anchor. Otherwise: `The anchor #x of <path as written> does not exist.`, or `The anchor #x does not exist.` on the page itself.

2. `src/hscaffold/module/spec/check/structure/navigation.py`
   `class SpecNavigationCheck(StructuralCheck)`: `NAME = SpecCheckName.NAVIGATION`.
   - For each page of `tree.pages()`, never for a README:
     - line 1: `No breadcrumb. Start the page with the links from the home page down to its folder.`
     - line 1: `No title. Write one "# " heading.`
     - `title_line`: `No status line. Write "**Status:**" below the title.` when no line outside code starts with `**Status:**`;
     - last line of the file: `No footer. End the page with a rule and a line that holds the up link.`
   - For each page, the README of its folder must link it from its `## Contents` section. Otherwise one finding per page on that README, at the line of `## Contents`, or 1 when it has none: `BR-F4-08 is not in the Contents.`, with the file name in place of the ID for a page with no ID.
   - A folder with no README: one finding on the page, line 1, `The folder has no README.md, so BR-F4-08 is in no Contents.`

Used:
- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `documents`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `document(path: Path) -> Optional[SpecDocument]`.
- `SpecDocument(path: Path, relative: str, text: str)` of `hscaffold.module.spec.check.document.document`: `path`, `relative`, `lines`, `masked`, `title_line`, `README = "README.md"`, `CONTENTS = "## Contents"`, `title() -> Optional[str]`, `sections() -> List[Tuple[int, str, str]]`, `links() -> List[Tuple[int, str]]` (line, target; code ignored), `anchors() -> Set[str]` (GitHub's anchors and HTML ids), `breadcrumb() -> Optional[str]`, `footer() -> Optional[str]`.
- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.

### <a id="k06"></a>K06: Tests of the specification check report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/check/report/test_report.py`

**Done when:** The file exists and `uv run ruff check tests/module/spec/check/report` passes. `uv run pytest tests/module/spec/check/report` fails only because `hscaffold.module.spec.check.report` does not exist yet.

**Brief:**

Write the tests, before the code, of `SpecCheckReport`, exactly on the pinned interface.

Specifications applied:
- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: the mock-up, the states Empty and Done, the non-interactive mode, the narrow terminals and the accessibility points. The questions, `--summary` and `--format json` are not delivered.
- REQ-T09-07, `docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md`.
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, criterion 1.

Cover: plain mode with no finding prints nothing at all; plain mode with findings prints one line each, starting with `FAIL`, with no icon, no colour, no header and no summary; a plain terminal under 80 columns gives the page its own line; rich mode prints the header, one `FAIL` line per page however many findings it has, each finding, the counts in the fixed order with the zeros, and the result; rich mode with no finding; the singular of one breach in one page.

Make a rich console as `tests/terminal/summary/conftest.py` does, with streams that say they are a terminal. For rich output, strip the ANSI codes and compare after `" ".join(output.split())`, because the console wraps and collapses spaces. One `TestSpecCheckReport` class, no mocks.

Interface (the tests and the code meet on it): `src/hscaffold/module/spec/check/report/report.py`
`class SpecCheckReport`: `__init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None`.
- `ORDER: ClassVar[Tuple[SpecCheckName, ...]]`: sections, ids, links, navigation, flowcharts.
- `WIDTH_COLS_MIN: ClassVar[int] = 80`.
- `write_report(self, folder: str, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None`. The findings come sorted and are printed in that order.

Plain mode (`console.probe.is_plain()`):
- no finding: nothing is written;
- each finding on one line: `FAIL  <page>  line <line>  <check>  <message>`;
- when `console.probe.width()` is known and under `WIDTH_COLS_MIN`: `FAIL  <page>`, then the finding line below.

Finding line, in both modes: `f"  line {line:<5}{check:<12}{message}"`.

Rich mode:
- header: `📚 Checking <folder>  <page_count> pages, <kind_count> kinds`, with the icon `console.theme.command_icon("spec")`;
- for each page with a breach, once: `❌ FAIL  <page>`, in the role `ThemeRole.ERROR`, then its finding lines;
- with findings: `Checks   sections 1   ids 1   links 1   navigation 1   flowcharts 1` in `ORDER`, zeros included, then `❌ Result   FAIL: 5 breaches in 3 pages. Exit code 1.` (`1 breach in 1 page` in the singular);
- with none: `✅ Result   ok: 214 pages, no breach. Exit code 0.`, in the role `ThemeRole.SUCCESS`.

Used:
- `TerminalConsole(probe: Optional[ModeProbe] = None)` of `hscaffold.terminal.console.console`: `write(text: str) -> None` (no wrapping), `text(text: str, role: Optional[ThemeRole] = None) -> None` (wraps and collapses spaces), `probe`, `theme`.
- `ModeProbe(environment, stdout, stdin)` of `hscaffold.terminal.mode.mode`: `is_plain() -> bool`, `width() -> Optional[int]`.
- `LineKind`, `ThemeRole` of `hscaffold.terminal.theme.enums`; `console.theme.icon(LineKind.FAILED)` is `❌` and `icon(LineKind.DONE)` is `✅`.
- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.

### <a id="k07"></a>K07: Tests of the check flow, one per acceptance criterion, its shared base and its speed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/test_flow.py`
- `tests/module/spec/check/helpers.py`
- `tests/module/spec/check/test_check.py`
- `tests/module/spec/check/test_speed.py`

**Done when:** The four files exist and `uv run ruff check tests/module/spec/test_flow.py tests/module/spec/check` passes on them. `uv run pytest tests/module/spec/test_flow.py tests/module/spec/check/test_check.py tests/module/spec/check/test_speed.py -n 2` fails only because `hscaffold.module.spec.flow` and `hscaffold.module.spec.check` do not exist yet.

**Brief:**

Write the tests, before the code, of `SpecCheck`, the flow behind `hscaffold spec check`, and of `SpecFlow`, the base the three specification flows share, exactly on the pinned interface.

Specifications applied:
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`: the main flow, error flow 2c and criteria 1 to 7.
- BR-F4-01 to BR-F4-03 and BR-F4-07: `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md`.
- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`.
- NFR-PERF-03, `docs/specs/05-non-functional/performance.md`.

`helpers.py` holds one class `CheckProject`: a project in `tmp_path` with a `harness.yaml`, a home folder and a specifications folder whose pages all pass: one use case with both diagrams, two business rules, one decision, one persona, their READMEs with Contents, breadcrumbs, footers and status lines. Build the sections of each page from the shipped templates of `src/hscaffold/module/spec/template/pages/`, so that the pages follow them. `tests/module/spec/page/creation/helpers.py` shows the configuration text. Give it methods to write, replace and remove a page, to take a snapshot and to create the flow with a plain console.

`test_check.py`, one `TestSpecCheck` class, one test per acceptance criterion 1 to 8 of `docs/tickets/T3.07/TICKET.md`, each through `check()` with the exit code and the printed line. Add: a tree just made by `SpecFolder.init` of `hscaffold.module.spec.folder.folder` passes; a project's template override changes the sections asked for; findings are sorted by page then line and two runs print the same text; the run changes no file; `modules.specs` false is refused; a folder outside the project is refused; a page that is not UTF-8 ends with exit code 2.

`test_speed.py`, one `TestSpeed` class: 1,000 generated pages with links and citations are read and checked in under 15 seconds. That is the Proposed 10 seconds plus the 50 percent that the page's Measure allows before a failure: say so in the docstring.

`test_flow.py`, one `TestSpecFlow` class, through a small concrete subclass: the default folder, the normalised folder (backslashes, trailing slash), each refused folder, and the module that is off.

No mocks and no `__init__.py`.

Interface (the tests and the code meet on it): 1. `src/hscaffold/module/spec/flow.py`
   `class SpecFlow(LifecycleFlow)`, the base of `SpecFolder`, `SpecPageCreation` and `SpecCheck`.
   - `DEFAULT_FOLDER: ClassVar[str] = "docs/specs"`, `MODULE_KEY: ClassVar[str] = "modules.specs"`.
   - `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. Calls `super().__init__(roots, AiToolScope.PROJECT, console)`. Attributes `root: Path` (the project root) and `folder: str`.
   - `_normalised_folder(self, folder: str) -> str`: `/` separators and no trailing `/`. Raises `SESpecFolderInvalid` (exit code 2) when it is empty, absolute or has a `.` or `..` segment.
   - `_spec_config(self) -> HarnessConfig`: raises `SELifecycleConfigRefused` when `harness.yaml` cannot be used, and `SESpecModuleOff` (exit code 1) when `modules.specs` is false.

2. `src/hscaffold/module/spec/check/check.py`
   `class SpecCheck(SpecFlow)`: `COMMAND: ClassVar[str] = "spec check"`, `FOLDER_KEY: ClassVar[str] = "specs.folder"`; `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`.
   - `read(self) -> SpecTree`: normalises the folder and reads every page, with a progress line on a rich terminal only. Raises `SESpecFolderInvalid`, `SESpecFolderMissing` (exit code 2, cause `Cannot check: docs/specs does not exist, the folder of specs.folder.`, action `Run hscaffold spec init, or name another folder with --folder.`) and `SESpecPageUnreadable` (exit code 2).
   - `findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]`: the findings of the five checks, sorted by page, line, check in report order (sections, ids, links, navigation, flowcharts) and message. The sections asked for are those of the project's template: its override under `.hscaffold/overrides/`, else the shipped one.
   - `check(self) -> ExitCode`: reads the configuration, then the tree, prints the report, and returns `ExitCode.SUCCESS` with no finding and `ExitCode.FAILURE` with one or more. It writes no file.

Plain output: nothing with no finding, else one line per finding, `FAIL  <page>  line <line>  <check>  <message>`, the page relative to the specifications folder with `/`.

Messages a test may meet: `"## Why" is blank. Write it, or "None" with a reason.`; `BR-F4-01 is also the ID of <paths>. Give one of them a new ID.`; `BR-F9-99 resolves to no page.`; `<target> does not exist.`; `The anchor #x of <path> does not exist.`; `No breadcrumb. Start the page with the links from the home page down to its folder.`; `No footer. End the page with a rule and a line that holds the up link.`; `BR-F4-08 is not in the Contents.`; `No mermaid flowchart under "## Flowchart". Every use case and every flow needs one, starting "flowchart TD" or "flowchart LR".`; `No mermaid sequenceDiagram under "## Sequence diagram". Every use case and every flow needs one.`

Used: `ScopeRoots(project: Path, home: Path)` of `hscaffold.model.lifecycle.root.roots`, `HarnessConfig` of `hscaffold.model.config.harness.config.config`, `TerminalConsole` of `hscaffold.terminal.console.console`, `ExitCode` of `hscaffold.exception.enums`, `SpecFinding(page, line, check, message)` of `hscaffold.model.spec.check.finding.finding`, `SpecTree` of `hscaffold.module.spec.check.tree.tree` with `documents` and `pages()`, and the exceptions of `hscaffold.module.spec.exception`.

### <a id="k08"></a>K08: Tests of the hscaffold spec check command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/command/spec/test_check.py`
- `tests/command/spec/test_spec.py`

**Done when:** Both files exist and `uv run ruff check tests/command/spec` passes. `uv run pytest tests/command/spec -n 2` fails only because `hscaffold.command.spec.check` does not exist yet.

**Brief:**

Write the tests, before the code, of the command class `SpecCheckCommand`, and extend `tests/command/spec/test_spec.py` for the new command of the `spec` group, exactly on the pinned interface.

Specifications applied:
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`: trigger, postconditions and error flow 2c.
- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: exit codes 0, 1 and 2.
- The repository layout, `docs/specs/03-technical/repository-layout.md`: `command/` holds no logic.

`test_check.py`, one `TestSpecCheckCommand` class, runs the application the way `tests/command/spec/test_new.py` does (`HscaffoldCommand().application()` through `ErrorReport().guard`, plain environment, current folder and home set to `tmp_path`). Cover: a small clean tree exits 0 and prints nothing; a blank section exits 1 and prints the page and the line; a folder that does not exist exits 2 and prints `specs.folder`; `--folder` checks that folder; a missing `harness.yaml` exits 2; the pinned names and helps. The clean tree needs one business rule with the sections of `src/hscaffold/module/spec/template/pages/business-rule.md`, its breadcrumb, status line, footer and the READMEs that its links name.

`test_spec.py`: keep every test, and add that the group holds `check` with its help and that `spec --help` lists it. No mocks.

Interface (the tests and the code meet on it): 1. `src/hscaffold/command/spec/check.py`
   `class SpecCheckCommand(LifecycleCommand)`, on `LifecycleCommand` of `hscaffold.command.lifecycle`.
   - `NAME: ClassVar[str] = "check"`
   - `HELP: ClassVar[str] = "Check the specifications: sections, IDs, links, navigation and flowcharts."`
   - `FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."`
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `callback(self) -> Callable[..., None]`: the bound `check` method.
   - `check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecCheckCommand.FOLDER_HELP)] = None) -> None`: calls `SpecCheck(self._roots(), folder).check()` and leaves with its exit code through `self._leave(ctx, code)`.

2. `src/hscaffold/command/spec/spec.py`
   - `SpecCommand.add_to` also registers `SpecCheckCommand()` after `SpecNewCommand()`.
   - `SpecCommand.HELP = "Create and check the specifications folder and its pages."`

Used: `SpecCheck(roots: ScopeRoots, folder: Optional[str] = None)` of `hscaffold.module.spec.check.check`, with `check(self) -> ExitCode`. Plain output: nothing with no finding, else one line per finding, `FAIL  <page>  line <line>  <check>  <message>`. A missing folder raises `SESpecFolderMissing`, which prints `Cannot check: docs/specs does not exist, the folder of specs.folder.` and exits 2.

### <a id="k09"></a>K09: The specification finding model and the check names

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K12](#k12), [K16](#k16), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/spec/check/__init__.py`
- `src/hscaffold/model/spec/check/enums.py`
- `src/hscaffold/model/spec/check/finding/__init__.py`
- `src/hscaffold/model/spec/check/finding/finding.py`
- `src/hscaffold/model/spec/check/finding/exception/__init__.py`
- `src/hscaffold/model/spec/check/finding/exception/spec_finding_exceptions.py`

**Done when:** `uv run pytest tests/model/spec/check -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/spec/check` and `uv run mypy src/hscaffold/model/spec/check` pass.

**Brief:**

Write the Pydantic model `SpecFinding`, its enum and its exceptions, exactly on the pinned interface, until the tests of `tests/model/spec/check/` pass.

Specifications applied:
- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: the columns of a finding. `coverage` and `gate` belong to T3.08 and are not added.
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`.
- D37, `docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md`, and D38 on kebab-case values.

Follow `src/hscaffold/model/spec/page/request.py` and `src/hscaffold/model/spec/kind/kind.py`: `model/` imports only `hscaffold.model` and `hscaffold.exception`, never logs and has no `@classmethod`. Each field has `Field(description=...)` and its own exception, raised with a cause and an action.

Interface (the tests and the code meet on it): Package `hscaffold.model.spec.check`.

1. `src/hscaffold/model/spec/check/enums.py`
   - `@unique class SpecCheckName(StrEnum)`: `FLOWCHARTS = "flowcharts"`, `IDS = "ids"`, `LINKS = "links"`, `NAVIGATION = "navigation"`, `SECTIONS = "sections"`.

2. `src/hscaffold/model/spec/check/finding/finding.py`
   - `class SpecFinding(BaseModel)`, with `model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)`.
   - `LINE_MIN: ClassVar[int] = 1`.
   - `page: str`: the path relative to the specifications folder, with `/`. Stripped. Refused when it is no string, is empty, holds a backslash, starts with `/` or a drive letter, or has an empty, `.` or `..` segment.
   - `line: int`: at least `LINE_MIN`. A `bool` is refused.
   - `check: SpecCheckName`: the member or its value.
   - `message: str`: stripped, not empty, on one line.
   - No field has a default. Validators are `validate_page`, `validate_line`, `validate_check` and `validate_message`, all `mode="before"`.

3. `src/hscaffold/model/spec/check/finding/exception/spec_finding_exceptions.py`, re-exported by `hscaffold.model.spec.check.finding.exception` in a sorted `__all__`
   - `SEInvalidSpecFindingException(SEInvalidModelException)`, then its subclasses `SESpecFindingInvalidCheck`, `SESpecFindingInvalidLine`, `SESpecFindingInvalidMessage`, `SESpecFindingInvalidPage`, each raised with `(cause: str, action: str)`.

### <a id="k10"></a>K10: Errors of the check in the SESpecError family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02), [K07](#k07) | [K12](#k12), [K17](#k17), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/exception/spec_errors.py`
- `src/hscaffold/module/spec/exception/__init__.py`

**Done when:** `uv run python -c "from hscaffold.module.spec.exception import SESpecFolderMissing, SESpecPageUnreadable; assert SESpecFolderMissing.EXIT_CODE == 2 and SESpecPageUnreadable.EXIT_CODE == 2"`, `uv run pytest tests/convention -n 2` and `uv run mypy src/hscaffold/module/spec/exception` pass.

**Brief:**

Add two errors to the `SESpecError` family, and change none of the existing ones.

Specifications applied:
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, error flow 2c: a missing folder exits 2.
- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: exit code 2 when the check could not run.

Keep the base first and the others sorted by name, each with its docstring and its `EXIT_CODE` listed under `Attributes:`. Add both names to the imports and to the sorted `__all__` of the package. The base's docstring says the family covers creating the folder and its pages: add checking them.

Interface (the tests and the code meet on it): `src/hscaffold/module/spec/exception/spec_errors.py`, re-exported by `hscaffold.module.spec.exception` in its sorted `__all__`:
- `class SESpecFolderMissing(SESpecError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when the specifications folder to check does not exist.
- `class SESpecPageUnreadable(SESpecError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when a page to check cannot be read as UTF-8 text.
Both are created with `(cause: str, action: str)`, as every `SEException`.

### <a id="k11"></a>K11: The shared base of the specification flows

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K17](#k17), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/flow.py`
- `src/hscaffold/module/spec/folder/folder.py`
- `src/hscaffold/module/spec/page/creation.py`

**Done when:** `uv run pytest tests/module/spec/test_flow.py tests/module/spec/folder tests/module/spec/page tests/command/spec/test_init.py tests/command/spec/test_new.py -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec` and `uv run mypy src/hscaffold/module/spec` pass, and `_normalised_folder` is defined once in `src/hscaffold/module/spec/`.

**Brief:**

Extract `SpecFlow`, the base of the specification flows, from the two flows that hold the same code twice, so that the check flow does not copy it a third time (AGENT.md, "Similar logic is written once").

Specifications applied:
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, step 2, whose flow will use the base.
- The repository layout, `docs/specs/03-technical/repository-layout.md`.

Move `DEFAULT_FOLDER`, `MODULE_KEY`, `_normalised_folder`, the read of `harness.yaml` with the refusal of a module that is off, and the attributes `root` and `folder` from `SpecFolder` and `SpecPageCreation` into `SpecFlow`. Both then subclass it and lose their copies. **Behaviour does not change**: same messages, same exceptions, same order of the refusals, same constructor signatures, and no existing test edited. `SpecFolder.init` and `SpecPageCreation.create_all` call `self._spec_config()` where they loaded the configuration. Keep each class's `Attributes:` and `Raises:` complete, and remove the imports left unused. Each class sets its own logger, and no logger goes to `super().__init__`.

Interface (the tests and the code meet on it): `src/hscaffold/module/spec/flow.py`
`class SpecFlow(LifecycleFlow)`, the base of `SpecFolder`, `SpecPageCreation` and `SpecCheck`.
- `DEFAULT_FOLDER: ClassVar[str] = "docs/specs"`, `MODULE_KEY: ClassVar[str] = "modules.specs"`.
- `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. Calls `super().__init__(roots, AiToolScope.PROJECT, console)`. Attributes `root: Path` (the project root) and `folder: str`.
- `_normalised_folder(self, folder: str) -> str`: `/` separators and no trailing `/`. Raises `SESpecFolderInvalid` (exit code 2) when it is empty, absolute or has a `.` or `..` segment.
- `_spec_config(self) -> HarnessConfig`: raises `SELifecycleConfigRefused` when `harness.yaml` cannot be used, and `SESpecModuleOff` (exit code 1) when `modules.specs` is false.

Unchanged: `SpecFolder(roots, engine_version, folder=None, assume_yes=False, template_set=None, section_check=None, console=None, logger=None)` and `SpecPageCreation(roots, folder=None, lock_timeout_s=None, catalog=None, console=None, logger=None)`, now subclasses of `SpecFlow`, with the same public methods.

### <a id="k12"></a>K12: The parsed document, the specification tree and the base of the checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09), [K10](#k10) | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/check/__init__.py`
- `src/hscaffold/module/spec/check/base.py`
- `src/hscaffold/module/spec/check/document/__init__.py`
- `src/hscaffold/module/spec/check/document/document.py`
- `src/hscaffold/module/spec/check/tree/__init__.py`
- `src/hscaffold/module/spec/check/tree/tree.py`
- `src/hscaffold/module/spec/check/tree/kinds.yaml`
- `src/hscaffold/module/spec/check/structure/__init__.py`

**Done when:** `uv run pytest tests/module/spec/check/document tests/module/spec/check/tree tests/module/spec/check/test_base.py -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/check` and `uv run mypy src/hscaffold/module/spec/check` pass.

**Brief:**

Write `SpecDocument`, `SpecTree` and `StructuralCheck`, exactly on the pinned interface, until their tests pass. The other checks are built on them.

Specifications applied:
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, steps 2 to 6.
- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`.
- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`: personas have the IDs `U<nn>`.
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.
- NFR-PERF-03, `docs/specs/05-non-functional/performance.md`: 1,000 pages in under 10 seconds. Parse each document once and keep what is computed, index the documents by ID and by resolved path, and compile each pattern once.

`kinds.yaml` has the shape of `src/hscaffold/module/spec/page/kind/kinds.yaml` and holds one kind: code `u`, prefix `U`, template `persona`, icon `🧑`, section `01-users/personas`, folder null, owner none, digits 2. It is apart because `hscaffold spec new` creates no persona: do not add the kind to the catalogue of `page/kind/`. Read both with `SpecKindCatalog`.

Reuse `PageTemplateSource.TEMPLATES_FOLDER`, `RetiredIdRecord.FILE_NAME`, and the constants of `SpecPageNavigation` (`SEPARATOR`, `RULE`) rather than writing them again. Create `structure/__init__.py` empty: other tasks add the checks there. Never log the content of a page, only paths and counts. A method that runs for every page or every line carries the `Notes:` bullet `- Runs for every event: ...` of AGENT.md, "Logging", instead of a log.

Interface (the tests and the code meet on it): Every class takes `logger: Optional[Logger] = None` as its last argument.

1. `src/hscaffold/module/spec/check/document/document.py`
   `class SpecDocument`: `__init__(self, path: Path, relative: str, text: str, logger: Optional[Logger] = None) -> None`.
   - Attributes: `path`, `relative` (relative to the specifications folder, with `/`), `lines: List[str]` (without endings), `masked: str` (the text with code fences, inline code and HTML comments replaced by spaces, line breaks and length kept).
   - ClassVars: `README = "README.md"`, `CONTENTS = "## Contents"`.
   - Every line number starts at 1.
   - `@property is_readme -> bool`: the file name is `README`.
   - `@property title_line -> int`: the line of the first `# ` heading, 1 when there is none.
   - `title(self) -> Optional[str]`: the text of that heading without `# `, stripped.
   - `headings(self) -> List[Tuple[int, int, str]]`: line, level and text of each heading outside code.
   - `sections(self) -> List[Tuple[int, str, str]]`: for each level-two heading, its line, the heading as written and right-stripped (`## Why`), and its raw body up to the next heading of level one or two, or up to the footer.
   - `links(self) -> List[Tuple[int, str]]`: line and target as written (no title, no angle brackets) of every inline link, image and reference definition outside code. Footnotes are left out.
   - `matches(self, pattern: str) -> List[Tuple[int, str]]`: line and whole text of each match of a pattern in `masked`.
   - `anchors(self) -> Set[str]`: GitHub's anchor of each heading, plus the `id` and `name` of HTML anchors. GitHub's anchor: links become their label, backticks go, lower case, every character that is no letter, digit, `_`, space or `-` goes (icons and U+FE0F included), each space becomes `-` with no stripping, and a repeated one gets `-1`, `-2`. `# 📏 BR-F4-01 One` gives `-br-f4-01-one`.
   - `diagrams(self, heading: str) -> List[List[str]]`: for each &#96;&#96;&#96;&#96; &#96;&#96;&#96;mermaid &#96;&#96;&#96;&#96; block of that section, its stripped lines, blank ones and those starting `%%` left out.
   - `breadcrumb(self) -> Optional[str]`: the first non-blank line, when it comes before the title, holds ` › ` and at least one link; else `None`.
   - `footer(self) -> Optional[str]`: the last non-blank line, when the non-blank line before it is `---` and it holds `⬆️`; else `None`.

2. `src/hscaffold/module/spec/check/tree/tree.py`
   `class SpecTree`: `__init__(self, folder: Path, kinds: Optional[List[SpecKind]] = None, logger: Optional[Logger] = None) -> None`.
   - Attributes: `folder`, `kinds` (by default the kinds of `SpecKindCatalog()` followed by those of the `kinds.yaml` beside this file, which holds the persona kind `u`), `documents: List[SpecDocument]`, empty at first.
   - `paths(self) -> List[Path]`: every `.md` file below the folder, sorted by relative path with `/`, but those below `_templates/`, those named `ids.md` and those below a folder whose name starts with a dot.
   - `add(self, path: Path) -> SpecDocument`: reads one UTF-8 file and adds it. Raises `SESpecPageUnreadable` (of `hscaffold.module.spec.exception`, exit code 2) when it cannot be read.
   - `pages(self) -> List[SpecDocument]`: the documents that are no README.
   - `readmes(self) -> List[SpecDocument]`: the others.
   - `id_of(self, document: SpecDocument) -> Optional[str]`: the ID that starts the file name, in upper case: `uc-f4-03-x.md` gives `UC-F4-03`, `d29-x.md` gives `D29`. The owned form `<letters>-<f or t><digits>-<digits>` is read for any prefix, the form `<letters><digits>` only for the prefix of a kind with no owner. `None` otherwise, and for a README.
   - `kind_of(self, document: SpecDocument) -> Optional[SpecKind]`: the kind of that ID, `None` when there is no ID or no such kind.
   - `holders(self, spec_id: str) -> List[SpecDocument]`: the pages whose `id_of` is that text.
   - `citation_pattern(self) -> str`: the pattern of an ID in a text, upper case only, built from `kinds`: `<PREFIX>-F<digits>-<n>` or `<PREFIX>-T<digits>-<n>` for a kind with an owner, `<PREFIX><n>` for one without, `<n>` having at least the kind's `digits`. No letter, digit, `_` or `-` touches it, and it is not followed by a dot and a digit.
   - `document(self, path: Path) -> Optional[SpecDocument]`: the document of a path, compared once resolved.

3. `src/hscaffold/module/spec/check/base.py`
   `class StructuralCheck(ABC)`: `NAME: ClassVar[SpecCheckName]`; `__init__(self, logger: Optional[Logger] = None) -> None`.
   - `_finding(self, document: SpecDocument, line: int, message: str) -> SpecFinding`, with `page=document.relative` and `check=self.NAME`.
   - `@abstractmethod check(self, tree: SpecTree) -> List[SpecFinding]`.

Used: `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`, `SpecKind` of `hscaffold.model.spec.kind.kind`, `SpecKindCatalog(folder: Optional[Path] = None).kinds()` of `hscaffold.module.spec.page.kind.catalog`.

### <a id="k13"></a>K13: The sections check and the flowcharts check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K12](#k12) | [K17](#k17), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/check/structure/section.py`
- `src/hscaffold/module/spec/check/structure/flowchart.py`

**Done when:** `uv run pytest tests/module/spec/check/structure/test_section.py tests/module/spec/check/structure/test_flowchart.py -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on both files pass.

**Brief:**

Write `SpecSectionCheck` and `SpecFlowchartCheck`, exactly on the pinned interface, until their tests pass.

Specifications applied:
- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`: extra sections are refused (Proposed there).
- BR-F4-07, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md`: not configurable, and only the presence and the opening keyword of each block are proved.
- D29, `docs/specs/06-decisions/product/d29-flowcharts-are-mandatory.md`.
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, steps 3 and 7, error flows 3a and 7a.

One finding per breach: a misplaced section is not also reported as missing, and a repeated one is judged for its order on its first heading only. Log the number of findings at `INFO` and never the text of a page.

Interface (the tests and the code meet on it): Both classes subclass `StructuralCheck` of `hscaffold.module.spec.check.base` and have `check(self, tree: SpecTree) -> List[SpecFinding]`. They judge `tree.pages()` only, and give one finding per breach, in page then line order.

1. `src/hscaffold/module/spec/check/structure/section.py`
   `class SpecSectionCheck(StructuralCheck)`: `NAME = SpecCheckName.SECTIONS`; `__init__(self, templates: Dict[str, List[str]], logger: Optional[Logger] = None) -> None`. `templates` gives, per kind code (`uc`), the level-two headings of its template in order (`## Summary`).
   - A page with no ID is skipped: the IDs check reports it.
   - ID but no kind, or a kind with no entry in `templates`: one finding at `title_line`, `No template for its kind NFR. Add one, or rename the page.` with the letters that start the ID.
   - Blank, at the heading: `"## Why" is blank. Write it, or "None" with a reason.` A body is blank when only blank lines, HTML comments and headings are left.
   - Missing, at `title_line`: `"## Why" is missing. Add it in the order of the template.`
   - Repeated, at each later heading: `"## Why" appears twice. Keep one.`
   - Not in the template, at the heading: `"## Notes" is not in the template. Remove it, or add it to the template.`
   - Misplaced, at the heading: `"## Preconditions" is out of order. Put it before "## Main flow".` It is reported for a heading that follows one the template puts after it, and names the first such heading of the page.

2. `src/hscaffold/module/spec/check/structure/flowchart.py`
   `class SpecFlowchartCheck(StructuralCheck)`: `NAME = SpecCheckName.FLOWCHARTS`; `KINDS: ClassVar[Tuple[str, ...]] = ("uc", "fl")`; `FLOWCHART = "## Flowchart"`; `SEQUENCE = "## Sequence diagram"`; `__init__(self, logger: Optional[Logger] = None) -> None`.
   - The line is the section's heading, or `title_line` when the page has no such section.
   - `No mermaid flowchart under "## Flowchart". Every use case and every flow needs one, starting "flowchart TD" or "flowchart LR".` unless one block of the section starts with one of the two and has at least one more line.
   - `No mermaid sequenceDiagram under "## Sequence diagram". Every use case and every flow needs one.` unless one block of the section starts with `sequenceDiagram` and has at least one more line.

Used:
- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `kind_of(document) -> Optional[SpecKind]`.
- `SpecDocument` of `hscaffold.module.spec.check.document.document`: `relative`, `title_line`, `sections() -> List[Tuple[int, str, str]]` (line, heading, body), `diagrams(heading: str) -> List[List[str]]` (per mermaid block, its stripped lines without blanks and `%%` comments).
- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.

### <a id="k14"></a>K14: The IDs check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K12](#k12) | [K17](#k17), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/check/structure/id.py`

**Done when:** `uv run pytest tests/module/spec/check/structure/test_id.py -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on `src/hscaffold/module/spec/check/structure/id.py` pass.

**Brief:**

Write `SpecIdCheck`, exactly on the pinned interface, until its tests pass.

Specifications applied:
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.
- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`.
- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`.
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, step 4.

A `match` on `SpecOwnerKind` decides the expected folder. Split the work into one helper per question (the name, the title, the folder, the duplicates, the citations), so that each stays short. Log the number of findings at `INFO` and never the text of a page.

Interface (the tests and the code meet on it): `src/hscaffold/module/spec/check/structure/id.py`
`class SpecIdCheck(StructuralCheck)`, on `StructuralCheck` of `hscaffold.module.spec.check.base`: `NAME = SpecCheckName.IDS`; `__init__(self, logger: Optional[Logger] = None) -> None`; `check(self, tree: SpecTree) -> List[SpecFinding]`.

For each page of `tree.pages()`, at `title_line` unless said otherwise:
- no ID: `No ID in the file name. Start it with the ID of the page.` Nothing but its citations is then judged;
- the ID does not match `tree.citation_pattern()`, for a known kind: `The ID BR-F4-1 does not have the form of its kind.`;
- the title exists and does not hold the ID: `The title does not hold BR-F4-01, the ID of the file name.` A page with no title is left to the navigation check;
- each later `# ` heading that holds an ID, at its line: `A second item, BR-F4-02, is in this page. Give it a page of its own.`;
- the page of a known kind is in the wrong folder: `BR-F4-01 is not in the folder of its kind and owner. Move it to 02-functional/f04-*/business-rules.` The right folder is `kind.section`, then for a kind with an owner a folder starting with the owner's letter in lower case, its number on two digits and a dash, then `kind.folder`. Deeper sub-folders are accepted. For a kind with no owner the message names `kind.section`;
- other pages hold the same ID: `BR-F4-01 is also the ID of <relative paths of the others, joined with a comma and a space>. Give one of them a new ID.`, on every holder.

For every document, READMEs included: each ID that `document.matches(tree.citation_pattern())` gives and that `tree.holders` finds nowhere, once per line and ID: `BR-F9-99 resolves to no page.`

Used:
- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `documents: List[SpecDocument]`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `kind_of(document) -> Optional[SpecKind]`, `holders(spec_id: str) -> List[SpecDocument]`, `citation_pattern() -> str`. Its default kinds are `uc`, `fl`, `br`, `e`, `s`, `req`, `i`, `d`, `q`, and `u` (prefix `U`, section `01-users/personas`, no owner, two digits).
- `SpecDocument` of `hscaffold.module.spec.check.document.document`: `relative`, `title_line`, `title() -> Optional[str]`, `headings() -> List[Tuple[int, int, str]]` (line, level, text), `matches(pattern: str) -> List[Tuple[int, str]]`, which ignores code and HTML comments.
- `SpecKind` of `hscaffold.model.spec.kind.kind`: `prefix`, `section`, `folder`, `owner: SpecOwnerKind`, `digits`.
- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.

### <a id="k15"></a>K15: The links check and the navigation check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K12](#k12) | [K17](#k17), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/check/structure/link.py`
- `src/hscaffold/module/spec/check/structure/navigation.py`

**Done when:** `uv run pytest tests/module/spec/check/structure/test_link.py tests/module/spec/check/structure/test_navigation.py -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on both files pass.

**Brief:**

Write `SpecLinkCheck` and `SpecNavigationCheck`, exactly on the pinned interface, until their tests pass.

Specifications applied:
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, steps 5 and 6, error flow 5a: the check needs no network, so import no network library.
- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`.
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`: a README is no item.
- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`, Exceptions.
- NFR-PERF-03, `docs/specs/05-non-functional/performance.md`: ask the file system once per resolved target and keep the answer, since thousands of links name the same pages.

The Contents is judged by its links and not by its ID column, because some READMEs of this repository leave that column empty. Reuse `PageTemplateSource.STATUS_PREFIX` for the status line. Log the number of findings at `INFO`, and at `WARNING` a Markdown file outside the tree that cannot be read.

Interface (the tests and the code meet on it): Both classes subclass `StructuralCheck` of `hscaffold.module.spec.check.base`, with `__init__(self, logger: Optional[Logger] = None) -> None` and `check(self, tree: SpecTree) -> List[SpecFinding]`.

1. `src/hscaffold/module/spec/check/structure/link.py`
   `class SpecLinkCheck(StructuralCheck)`: `NAME = SpecCheckName.LINKS`.
   - Judges the links of every document of `tree.documents`, READMEs included, at the line of the link.
   - A target with a scheme (`https:`, `mailto:`), or starting with `/`, is left alone. Nothing is ever fetched.
   - The path is percent-decoded and resolved from the folder of the document. Any file or folder that exists is accepted, inside the specifications folder or not. Otherwise: `<target as written> does not exist.`
   - An anchor is judged on the page itself (`#x`) and on a `.md` file. It is percent-decoded, loses U+FE0F and must be in `SpecDocument.anchors()`. A `.md` file outside the tree is read once as a `SpecDocument`, and one that cannot be read counts as having no anchor. Otherwise: `The anchor #x of <path as written> does not exist.`, or `The anchor #x does not exist.` on the page itself.

2. `src/hscaffold/module/spec/check/structure/navigation.py`
   `class SpecNavigationCheck(StructuralCheck)`: `NAME = SpecCheckName.NAVIGATION`.
   - For each page of `tree.pages()`, never for a README:
     - line 1: `No breadcrumb. Start the page with the links from the home page down to its folder.`
     - line 1: `No title. Write one "# " heading.`
     - `title_line`: `No status line. Write "**Status:**" below the title.` when no line outside code starts with `**Status:**`;
     - last line of the file: `No footer. End the page with a rule and a line that holds the up link.`
   - For each page, the README of its folder must link it from its `## Contents` section. Otherwise one finding per page on that README, at the line of `## Contents`, or 1 when it has none: `BR-F4-08 is not in the Contents.`, with the file name in place of the ID for a page with no ID.
   - A folder with no README: one finding on the page, line 1, `The folder has no README.md, so BR-F4-08 is in no Contents.`

Used:
- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `documents`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `document(path: Path) -> Optional[SpecDocument]`.
- `SpecDocument(path: Path, relative: str, text: str)` of `hscaffold.module.spec.check.document.document`: `path`, `relative`, `lines`, `masked`, `title_line`, `README = "README.md"`, `CONTENTS = "## Contents"`, `title() -> Optional[str]`, `sections() -> List[Tuple[int, str, str]]`, `links() -> List[Tuple[int, str]]` (line, target; code ignored), `anchors() -> Set[str]` (GitHub's anchors and HTML ids), `breadcrumb() -> Optional[str]`, `footer() -> Optional[str]`.
- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.

### <a id="k16"></a>K16: The specification check report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K09](#k09), [K12](#k12) | [K17](#k17), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/check/report/__init__.py`
- `src/hscaffold/module/spec/check/report/report.py`

**Done when:** `uv run pytest tests/module/spec/check/report -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on `src/hscaffold/module/spec/check/report` pass.

**Brief:**

Write `SpecCheckReport`, exactly on the pinned interface, until its tests pass.

Specifications applied:
- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: mock-up, states, plain output and accessibility. The questions, `--summary` and `--format json` are not part of this ticket.
- REQ-T09-07, `docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md`: icons and colours come from the theme.
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`.

Everything goes through `TerminalConsole`, never `print`. Use `write` for a line whose columns must be kept, and `text` with a role for a coloured line. The report sorts nothing: it groups neighbouring findings of one page. Log the counts at `INFO`.

Interface (the tests and the code meet on it): `src/hscaffold/module/spec/check/report/report.py`
`class SpecCheckReport`: `__init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None`.
- `ORDER: ClassVar[Tuple[SpecCheckName, ...]]`: sections, ids, links, navigation, flowcharts.
- `WIDTH_COLS_MIN: ClassVar[int] = 80`.
- `write_report(self, folder: str, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None`. The findings come sorted and are printed in that order.

Plain mode (`console.probe.is_plain()`):
- no finding: nothing is written;
- each finding on one line: `FAIL  <page>  line <line>  <check>  <message>`;
- when `console.probe.width()` is known and under `WIDTH_COLS_MIN`: `FAIL  <page>`, then the finding line below.

Finding line, in both modes: `f"  line {line:<5}{check:<12}{message}"`.

Rich mode:
- header: `📚 Checking <folder>  <page_count> pages, <kind_count> kinds`, with the icon `console.theme.command_icon("spec")`;
- for each page with a breach, once: `❌ FAIL  <page>`, in the role `ThemeRole.ERROR`, then its finding lines;
- with findings: `Checks   sections 1   ids 1   links 1   navigation 1   flowcharts 1` in `ORDER`, zeros included, then `❌ Result   FAIL: 5 breaches in 3 pages. Exit code 1.` (`1 breach in 1 page` in the singular);
- with none: `✅ Result   ok: 214 pages, no breach. Exit code 0.`, in the role `ThemeRole.SUCCESS`.

Used:
- `TerminalConsole(probe: Optional[ModeProbe] = None)` of `hscaffold.terminal.console.console`: `write(text: str) -> None` (no wrapping), `text(text: str, role: Optional[ThemeRole] = None) -> None` (wraps and collapses spaces), `probe`, `theme`.
- `ModeProbe(environment, stdout, stdin)` of `hscaffold.terminal.mode.mode`: `is_plain() -> bool`, `width() -> Optional[int]`.
- `LineKind`, `ThemeRole` of `hscaffold.terminal.theme.enums`; `console.theme.icon(LineKind.FAILED)` is `❌` and `icon(LineKind.DONE)` is `✅`.
- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.

### <a id="k17"></a>K17: The check flow behind hscaffold spec check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K10](#k10), [K11](#k11), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | [K18](#k18), [K19](#k19), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/check/check.py`

**Done when:** `uv run pytest tests/module/spec -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec` and `uv run mypy src/hscaffold/module/spec` pass.

**Brief:**

Write `SpecCheck`, the flow that reads the tree, runs the five checks and prints the report, exactly on the pinned interface, until its tests pass.

Specifications applied:
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`: main flow steps 1 to 7 and 9, error flow 2c. Step 8, the semantic checks, belongs to T3.32 and later.
- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: exit codes, the Loading state.
- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`, Configurable: the project's template gives the sections.
- BR-F4-06, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md`.
- NFR-PERF-03, `docs/specs/05-non-functional/performance.md`.

How: the sections of each kind of `tree.kinds` whose template is one of `SpecTemplateSet().entries()` are `TemplateSectionCheck().sections(PageTemplateSource(self.root, self.folder).text(kind, config))`. A kind with no such template stays out of the mapping, so that its pages are reported as having none. On a rich console only, `ProgressTracker(self.console, 1)` shows the reading: `begin_step(f"Checking {self.folder}", <number of files>, "pages")`, one `advance()` per file, `end_step()`, ended as failed if a page cannot be read. In plain mode it is not used, since it would print lines. The page count of the report is `len(tree.pages())` and the kind count is the number of kinds those pages have.

If a check itself is wrong, its file belongs to another task: report it in `blocked_by`.

Interface (the tests and the code meet on it): 1. `src/hscaffold/module/spec/flow.py`
   `class SpecFlow(LifecycleFlow)`, the base of `SpecFolder`, `SpecPageCreation` and `SpecCheck`.
   - `DEFAULT_FOLDER: ClassVar[str] = "docs/specs"`, `MODULE_KEY: ClassVar[str] = "modules.specs"`.
   - `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. Calls `super().__init__(roots, AiToolScope.PROJECT, console)`. Attributes `root: Path` (the project root) and `folder: str`.
   - `_normalised_folder(self, folder: str) -> str`: `/` separators and no trailing `/`. Raises `SESpecFolderInvalid` (exit code 2) when it is empty, absolute or has a `.` or `..` segment.
   - `_spec_config(self) -> HarnessConfig`: raises `SELifecycleConfigRefused` when `harness.yaml` cannot be used, and `SESpecModuleOff` (exit code 1) when `modules.specs` is false.

2. `src/hscaffold/module/spec/check/check.py`
   `class SpecCheck(SpecFlow)`: `COMMAND: ClassVar[str] = "spec check"`, `FOLDER_KEY: ClassVar[str] = "specs.folder"`; `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`.
   - `read(self) -> SpecTree`: normalises the folder and reads every page, with a progress line on a rich terminal only. Raises `SESpecFolderInvalid`, `SESpecFolderMissing` (exit code 2, cause `Cannot check: docs/specs does not exist, the folder of specs.folder.`, action `Run hscaffold spec init, or name another folder with --folder.`) and `SESpecPageUnreadable` (exit code 2).
   - `findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]`: the findings of the five checks, sorted by page, line, check in report order (sections, ids, links, navigation, flowcharts) and message. The sections asked for are those of the project's template: its override under `.hscaffold/overrides/`, else the shipped one.
   - `check(self) -> ExitCode`: reads the configuration, then the tree, prints the report, and returns `ExitCode.SUCCESS` with no finding and `ExitCode.FAILURE` with one or more. It writes no file.

Used:
- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `kinds`, `documents`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `kind_of(document) -> Optional[SpecKind]`.
- The checks of `hscaffold.module.spec.check.structure`, each with `check(tree: SpecTree) -> List[SpecFinding]`: `section.SpecSectionCheck(templates: Dict[str, List[str]])`, `id.SpecIdCheck()`, `link.SpecLinkCheck()`, `navigation.SpecNavigationCheck()`, `flowchart.SpecFlowchartCheck()`.
- `SpecCheckReport(console: TerminalConsole)` of `hscaffold.module.spec.check.report.report`: `ORDER: ClassVar[Tuple[SpecCheckName, ...]]`, `write_report(folder: str, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None`.
- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`.
- `PageTemplateSource(root: Path, folder: str).text(kind: SpecKind, config: HarnessConfig) -> str` of `hscaffold.module.spec.page.template`, `TemplateSectionCheck().sections(text: str) -> List[str]` of `hscaffold.module.spec.template.section.check`, `SpecTemplateSet().entries() -> List[SpecTemplate]` of `hscaffold.module.spec.template.set`, `ProgressTracker` of `hscaffold.terminal.progress.progress`.

### <a id="k18"></a>K18: The command class of hscaffold spec check, registered in the spec group

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K17](#k17) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/spec/check.py`
- `src/hscaffold/command/spec/spec.py`

**Done when:** `uv run pytest tests/command -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold/command` pass, and `uv run hscaffold spec check --help` shows the help.

**Brief:**

Write `SpecCheckCommand` and register it in the `spec` group, exactly on the pinned interface, until the tests pass.

Specifications applied:
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`: the command (Proposed name) and its exit codes.
- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`.
- The repository layout, `docs/specs/03-technical/repository-layout.md`: a command class holds no logic, so no branch, loop, `try`, `with` or comprehension.

Follow `src/hscaffold/command/spec/new.py`, its docstring with usage and exit codes included: 0 with no breach, 1 with one or a module that is off, 2 when the check could not run (no `harness.yaml`, no folder, an invalid folder, an unreadable page). `--path`, `--changed`, `--base`, `--format` and `--summary` are Proposed and not delivered: do not add them.

Interface (the tests and the code meet on it): 1. `src/hscaffold/command/spec/check.py`
   `class SpecCheckCommand(LifecycleCommand)`, on `LifecycleCommand` of `hscaffold.command.lifecycle`.
   - `NAME: ClassVar[str] = "check"`
   - `HELP: ClassVar[str] = "Check the specifications: sections, IDs, links, navigation and flowcharts."`
   - `FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."`
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `callback(self) -> Callable[..., None]`: the bound `check` method.
   - `check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecCheckCommand.FOLDER_HELP)] = None) -> None`: calls `SpecCheck(self._roots(), folder).check()` and leaves with its exit code through `self._leave(ctx, code)`.

2. `src/hscaffold/command/spec/spec.py`
   - `SpecCommand.add_to` also registers `SpecCheckCommand()` after `SpecNewCommand()`.
   - `SpecCommand.HELP = "Create and check the specifications folder and its pages."`

Used: `SpecCheck(roots: ScopeRoots, folder: Optional[str] = None)` of `hscaffold.module.spec.check.check`, with `check(self) -> ExitCode`. Plain output: nothing with no finding, else one line per finding, `FAIL  <page>  line <line>  <check>  <message>`. A missing folder raises `SESpecFolderMissing`, which prints `Cannot check: docs/specs does not exist, the folder of specs.folder.` and exits 2.

### <a id="k19"></a>K19: First run on this repository's own specifications, every finding listed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K17](#k17) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/check/repository/test_repository.py`
- `tests/module/spec/check/repository/known-findings.yaml`

**Done when:** `uv run pytest tests/module/spec/check/repository -n 2`, `uv run ruff check tests/module/spec/check/repository` and `uv run pytest tests/convention -n 2` pass, and removing one line of `known-findings.yaml` makes the first test fail and name that finding.

**Brief:**

Run the check for the first time on this repository's own `docs/specs/`, list every finding in `known-findings.yaml`, and write the test that fails on any finding not listed there. The list can only be made by running the finished check, so this task comes after the code, and both files are yours to write although they are under `tests/`.

Specifications applied:
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, criterion 9, and criterion 9 of `docs/tickets/T3.07/TICKET.md`: every finding is fixed or listed. The pages of `docs/specs/` are read-only for agents, so every finding is listed and none is fixed here.
- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`.

1. This repository has no `harness.yaml`, so do not run the command. Load a minimal configuration, the text of `tests/module/spec/page/creation/helpers.py`, from a file in a temporary folder with `HarnessConfigFile`, then call `read()` and `findings(tree, config)` of a `SpecCheck` whose project root is the repository.
2. Read the findings before you list them. **A finding that is wrong under the specifications is a fault of a check, never a line of the list**: report it in `blocked_by` with the file of that check and an example. Pages with no ID outside the kind folders (vision, roadmap, non-functional topics, the repository layout) are expected findings of BR-F4-01.
3. Write `known-findings.yaml`: a mapping with the key `findings`, a list of `page`, `check` and `message`, sorted. Leave the line out, so that an edit elsewhere in a page does not break the test. Start the file with a comment that says what it is, that a line goes once its page is fixed, and that no line is added for a new page.
4. `test_repository.py`, one `TestRepository` class: `test_every_finding_of_the_repository_is_listed` names each finding that is not listed, with its line, and `test_the_list_is_sorted_and_holds_no_double`. A listed finding that no longer exists does not fail, so that fixing a page never breaks the suite.

In your hand-off, give the number of findings per check and the pages concerned, for the review and the ticket's documents.

Interface (the tests and the code meet on it): Used, already written:
- `SpecCheck(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None)` of `hscaffold.module.spec.check.check`: `read(self) -> SpecTree`, `findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]`, sorted by page then line.
- `SpecFinding` of `hscaffold.model.spec.check.finding.finding`: `page: str`, `line: int`, `check: SpecCheckName`, `message: str`.
- `ScopeRoots(project: Path, home: Path)` of `hscaffold.model.lifecycle.root.roots`.
- `HarnessConfigFile().load(path: Path) -> HarnessConfig` of `hscaffold.config.harness_config_file`.

### <a id="k20"></a>K20: READMEs of the spec module, the spec models and the command folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/module/spec/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/module/spec/.graphify/graph.svg`
- `src/hscaffold/model/spec/README.md`
- `src/hscaffold/model/spec/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/model/spec/.graphify/graph.svg`
- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/command/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` print nothing.

**Brief:**

Update the three READMEs for the specification checks, then redraw their graphs (TKT-29, the `readme` skill). Read the code first and state only what it does.

Specifications applied:
- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`.
- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`.
- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`.
- BR-F4-07, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md`.

`src/hscaffold/module/spec/README.md`:
- the status note, which still names the checks as what comes next;
- the rows of UC-F4-03 and S-F4-01 in the table of what it delivers;
- how `spec check` works, with a Mermaid flowchart: configuration, tree, the five checks, report, exit code;
- one table of the five checks with what each refuses, and what is left alone: code, remote links, `_templates/`, `ids.md`, and the breadcrumb and footer of a README;
- `SpecFlow`, the base the three flows now share: correct the sentence that says `SpecFolder` is the one class and extends `LifecycleFlow`, and the mentions of `_load_config`;
- the structure tree, the usage with exit codes 0, 1 and 2, and the list of known findings of this repository, with a link to `tests/module/spec/check/repository/known-findings.yaml`.

`src/hscaffold/model/spec/README.md`: add `SpecFinding`, `SpecCheckName` and their exceptions.

`src/hscaffold/command/README.md`: add `hscaffold spec check [--folder <path>]`, its output and its exit codes.

Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`, then correct the edge counts the README quotes. Write plain British English with no em dash. The README of a container folder above these three is not yours.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the specification finding model and the check names",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/spec/check/test_enums.py",
      "tests/model/spec/check/finding/test_finding.py"
    ],
    "brief": "Write the tests, before the code, of the model `SpecFinding` and of the enum `SpecCheckName`, exactly on the pinned interface.\n\nSpecifications applied:\n- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: a finding has a page, a line, a check and a message, and the check names are a fixed set.\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`.\n- D37, `docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md`.\n\nFollow AGENT.md, \"Tests\": no `__init__.py`, no `unittest.mock`, and the specific exception asserted. `test_enums.py` has one `TestEnums` class. `test_finding.py` has one `TestSpecFinding` class with `test_defaults` (no field has a default, so a missing field is refused), `test_full_valid_construction`, `test_none_becomes_the_default` (here `None` is refused by each field's own exception, since none has a default), `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Use `tests/model/spec/page/test_request.py` as the model of style.\n\nCover: line 0, a negative line, a `bool` and a text line; an empty page, a page with a backslash, an absolute page and one with a `..` segment; a message that is empty or has several lines; an unknown check; a check given as its value or as the enum member.\n\nInterface (the tests and the code meet on it): Package `hscaffold.model.spec.check`.\n\n1. `src/hscaffold/model/spec/check/enums.py`\n   - `@unique class SpecCheckName(StrEnum)`: `FLOWCHARTS = \"flowcharts\"`, `IDS = \"ids\"`, `LINKS = \"links\"`, `NAVIGATION = \"navigation\"`, `SECTIONS = \"sections\"`.\n\n2. `src/hscaffold/model/spec/check/finding/finding.py`\n   - `class SpecFinding(BaseModel)`, with `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True)`.\n   - `LINE_MIN: ClassVar[int] = 1`.\n   - `page: str`: the path relative to the specifications folder, with `/`. Stripped. Refused when it is no string, is empty, holds a backslash, starts with `/` or a drive letter, or has an empty, `.` or `..` segment.\n   - `line: int`: at least `LINE_MIN`. A `bool` is refused.\n   - `check: SpecCheckName`: the member or its value.\n   - `message: str`: stripped, not empty, on one line.\n   - No field has a default. Validators are `validate_page`, `validate_line`, `validate_check` and `validate_message`, all `mode=\"before\"`.\n\n3. `src/hscaffold/model/spec/check/finding/exception/spec_finding_exceptions.py`, re-exported by `hscaffold.model.spec.check.finding.exception` in a sorted `__all__`\n   - `SEInvalidSpecFindingException(SEInvalidModelException)`, then its subclasses `SESpecFindingInvalidCheck`, `SESpecFindingInvalidLine`, `SESpecFindingInvalidMessage`, `SESpecFindingInvalidPage`, each raised with `(cause: str, action: str)`.",
    "done_when": "Both files exist and `uv run ruff check tests/model/spec/check` passes. `uv run pytest tests/model/spec/check -n 2` fails only because `hscaffold.model.spec.check` does not exist yet.",
    "interface": "Package `hscaffold.model.spec.check`.\n\n1. `src/hscaffold/model/spec/check/enums.py`\n   - `@unique class SpecCheckName(StrEnum)`: `FLOWCHARTS = \"flowcharts\"`, `IDS = \"ids\"`, `LINKS = \"links\"`, `NAVIGATION = \"navigation\"`, `SECTIONS = \"sections\"`.\n\n2. `src/hscaffold/model/spec/check/finding/finding.py`\n   - `class SpecFinding(BaseModel)`, with `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True)`.\n   - `LINE_MIN: ClassVar[int] = 1`.\n   - `page: str`: the path relative to the specifications folder, with `/`. Stripped. Refused when it is no string, is empty, holds a backslash, starts with `/` or a drive letter, or has an empty, `.` or `..` segment.\n   - `line: int`: at least `LINE_MIN`. A `bool` is refused.\n   - `check: SpecCheckName`: the member or its value.\n   - `message: str`: stripped, not empty, on one line.\n   - No field has a default. Validators are `validate_page`, `validate_line`, `validate_check` and `validate_message`, all `mode=\"before\"`.\n\n3. `src/hscaffold/model/spec/check/finding/exception/spec_finding_exceptions.py`, re-exported by `hscaffold.model.spec.check.finding.exception` in a sorted `__all__`\n   - `SEInvalidSpecFindingException(SEInvalidModelException)`, then its subclasses `SESpecFindingInvalidCheck`, `SESpecFindingInvalidLine`, `SESpecFindingInvalidMessage`, `SESpecFindingInvalidPage`, each raised with `(cause: str, action: str)`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the parsed document, the specification tree and the base of the checks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/check/document/test_document.py",
      "tests/module/spec/check/tree/test_tree.py",
      "tests/module/spec/check/test_base.py"
    ],
    "brief": "Write the tests, before the code, of `SpecDocument` (one parsed Markdown page), `SpecTree` (every page of the folder, with its ID and kind) and `StructuralCheck` (the abstract base of the checks), exactly on the pinned interface.\n\nSpecifications applied:\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, steps 2 to 6.\n- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`: the parts of a page.\n- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`: the form of an ID.\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`: a README is not an item.\n\nCover for the document: headings, links and IDs inside code fences, inline code and HTML comments are ignored, while line numbers stay right after a multi-line fence; a link whose text spans two lines; a target with a title, in angle brackets or with parentheses; a reference definition; section bodies, the last one stopping before the footer; a page without footer or breadcrumb; GitHub anchors of headings with an icon, a link, inline code and a repeated title; an explicit `<a id=\"s10\">`; mermaid blocks, including one that is empty or holds only comments.\n\nCover for the tree: the files left out (`_templates/`, `ids.md`, hidden folders, files that are not `.md`); sorted paths; IDs `UC-F4-03`, `REQ-T01-03`, `D29`, `Q1` and `U02` from file names; a name with no ID; an owned name of an unknown kind; two holders of one ID; the kinds, the persona kind included; the citation pattern against `T3.07`, `S10`, `E3.2`, `U2` and `Q1.2`, which are no IDs; a file that is not UTF-8.\n\nCover for the base, through a small concrete subclass: a finding carries the check's name and the document's relative path.\n\nBuild the pages in `tmp_path`. Follow AGENT.md, \"Tests\": one `Test<Subject>` class per file, real files, no mocks.\n\nInterface (the tests and the code meet on it): Every class takes `logger: Optional[Logger] = None` as its last argument.\n\n1. `src/hscaffold/module/spec/check/document/document.py`\n   `class SpecDocument`: `__init__(self, path: Path, relative: str, text: str, logger: Optional[Logger] = None) -> None`.\n   - Attributes: `path`, `relative` (relative to the specifications folder, with `/`), `lines: List[str]` (without endings), `masked: str` (the text with code fences, inline code and HTML comments replaced by spaces, line breaks and length kept).\n   - ClassVars: `README = \"README.md\"`, `CONTENTS = \"## Contents\"`.\n   - Every line number starts at 1.\n   - `@property is_readme -> bool`: the file name is `README`.\n   - `@property title_line -> int`: the line of the first `# ` heading, 1 when there is none.\n   - `title(self) -> Optional[str]`: the text of that heading without `# `, stripped.\n   - `headings(self) -> List[Tuple[int, int, str]]`: line, level and text of each heading outside code.\n   - `sections(self) -> List[Tuple[int, str, str]]`: for each level-two heading, its line, the heading as written and right-stripped (`## Why`), and its raw body up to the next heading of level one or two, or up to the footer.\n   - `links(self) -> List[Tuple[int, str]]`: line and target as written (no title, no angle brackets) of every inline link, image and reference definition outside code. Footnotes are left out.\n   - `matches(self, pattern: str) -> List[Tuple[int, str]]`: line and whole text of each match of a pattern in `masked`.\n   - `anchors(self) -> Set[str]`: GitHub's anchor of each heading, plus the `id` and `name` of HTML anchors. GitHub's anchor: links become their label, backticks go, lower case, every character that is no letter, digit, `_`, space or `-` goes (icons and U+FE0F included), each space becomes `-` with no stripping, and a repeated one gets `-1`, `-2`. `# 📏 BR-F4-01 One` gives `-br-f4-01-one`.\n   - `diagrams(self, heading: str) -> List[List[str]]`: for each ```` ```mermaid ```` block of that section, its stripped lines, blank ones and those starting `%%` left out.\n   - `breadcrumb(self) -> Optional[str]`: the first non-blank line, when it comes before the title, holds ` › ` and at least one link; else `None`.\n   - `footer(self) -> Optional[str]`: the last non-blank line, when the non-blank line before it is `---` and it holds `⬆️`; else `None`.\n\n2. `src/hscaffold/module/spec/check/tree/tree.py`\n   `class SpecTree`: `__init__(self, folder: Path, kinds: Optional[List[SpecKind]] = None, logger: Optional[Logger] = None) -> None`.\n   - Attributes: `folder`, `kinds` (by default the kinds of `SpecKindCatalog()` followed by those of the `kinds.yaml` beside this file, which holds the persona kind `u`), `documents: List[SpecDocument]`, empty at first.\n   - `paths(self) -> List[Path]`: every `.md` file below the folder, sorted by relative path with `/`, but those below `_templates/`, those named `ids.md` and those below a folder whose name starts with a dot.\n   - `add(self, path: Path) -> SpecDocument`: reads one UTF-8 file and adds it. Raises `SESpecPageUnreadable` (of `hscaffold.module.spec.exception`, exit code 2) when it cannot be read.\n   - `pages(self) -> List[SpecDocument]`: the documents that are no README.\n   - `readmes(self) -> List[SpecDocument]`: the others.\n   - `id_of(self, document: SpecDocument) -> Optional[str]`: the ID that starts the file name, in upper case: `uc-f4-03-x.md` gives `UC-F4-03`, `d29-x.md` gives `D29`. The owned form `<letters>-<f or t><digits>-<digits>` is read for any prefix, the form `<letters><digits>` only for the prefix of a kind with no owner. `None` otherwise, and for a README.\n   - `kind_of(self, document: SpecDocument) -> Optional[SpecKind]`: the kind of that ID, `None` when there is no ID or no such kind.\n   - `holders(self, spec_id: str) -> List[SpecDocument]`: the pages whose `id_of` is that text.\n   - `citation_pattern(self) -> str`: the pattern of an ID in a text, upper case only, built from `kinds`: `<PREFIX>-F<digits>-<n>` or `<PREFIX>-T<digits>-<n>` for a kind with an owner, `<PREFIX><n>` for one without, `<n>` having at least the kind's `digits`. No letter, digit, `_` or `-` touches it, and it is not followed by a dot and a digit.\n   - `document(self, path: Path) -> Optional[SpecDocument]`: the document of a path, compared once resolved.\n\n3. `src/hscaffold/module/spec/check/base.py`\n   `class StructuralCheck(ABC)`: `NAME: ClassVar[SpecCheckName]`; `__init__(self, logger: Optional[Logger] = None) -> None`.\n   - `_finding(self, document: SpecDocument, line: int, message: str) -> SpecFinding`, with `page=document.relative` and `check=self.NAME`.\n   - `@abstractmethod check(self, tree: SpecTree) -> List[SpecFinding]`.\n\nUsed: `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`, `SpecKind` of `hscaffold.model.spec.kind.kind`, `SpecKindCatalog(folder: Optional[Path] = None).kinds()` of `hscaffold.module.spec.page.kind.catalog`.",
    "done_when": "The three files exist and `uv run ruff check tests/module/spec/check` passes on them. `uv run pytest tests/module/spec/check/document tests/module/spec/check/tree tests/module/spec/check/test_base.py -n 2` fails only because `hscaffold.module.spec.check` does not exist yet.",
    "interface": "Every class takes `logger: Optional[Logger] = None` as its last argument.\n\n1. `src/hscaffold/module/spec/check/document/document.py`\n   `class SpecDocument`: `__init__(self, path: Path, relative: str, text: str, logger: Optional[Logger] = None) -> None`.\n   - Attributes: `path`, `relative` (relative to the specifications folder, with `/`), `lines: List[str]` (without endings), `masked: str` (the text with code fences, inline code and HTML comments replaced by spaces, line breaks and length kept).\n   - ClassVars: `README = \"README.md\"`, `CONTENTS = \"## Contents\"`.\n   - Every line number starts at 1.\n   - `@property is_readme -> bool`: the file name is `README`.\n   - `@property title_line -> int`: the line of the first `# ` heading, 1 when there is none.\n   - `title(self) -> Optional[str]`: the text of that heading without `# `, stripped.\n   - `headings(self) -> List[Tuple[int, int, str]]`: line, level and text of each heading outside code.\n   - `sections(self) -> List[Tuple[int, str, str]]`: for each level-two heading, its line, the heading as written and right-stripped (`## Why`), and its raw body up to the next heading of level one or two, or up to the footer.\n   - `links(self) -> List[Tuple[int, str]]`: line and target as written (no title, no angle brackets) of every inline link, image and reference definition outside code. Footnotes are left out.\n   - `matches(self, pattern: str) -> List[Tuple[int, str]]`: line and whole text of each match of a pattern in `masked`.\n   - `anchors(self) -> Set[str]`: GitHub's anchor of each heading, plus the `id` and `name` of HTML anchors. GitHub's anchor: links become their label, backticks go, lower case, every character that is no letter, digit, `_`, space or `-` goes (icons and U+FE0F included), each space becomes `-` with no stripping, and a repeated one gets `-1`, `-2`. `# 📏 BR-F4-01 One` gives `-br-f4-01-one`.\n   - `diagrams(self, heading: str) -> List[List[str]]`: for each ```` ```mermaid ```` block of that section, its stripped lines, blank ones and those starting `%%` left out.\n   - `breadcrumb(self) -> Optional[str]`: the first non-blank line, when it comes before the title, holds ` › ` and at least one link; else `None`.\n   - `footer(self) -> Optional[str]`: the last non-blank line, when the non-blank line before it is `---` and it holds `⬆️`; else `None`.\n\n2. `src/hscaffold/module/spec/check/tree/tree.py`\n   `class SpecTree`: `__init__(self, folder: Path, kinds: Optional[List[SpecKind]] = None, logger: Optional[Logger] = None) -> None`.\n   - Attributes: `folder`, `kinds` (by default the kinds of `SpecKindCatalog()` followed by those of the `kinds.yaml` beside this file, which holds the persona kind `u`), `documents: List[SpecDocument]`, empty at first.\n   - `paths(self) -> List[Path]`: every `.md` file below the folder, sorted by relative path with `/`, but those below `_templates/`, those named `ids.md` and those below a folder whose name starts with a dot.\n   - `add(self, path: Path) -> SpecDocument`: reads one UTF-8 file and adds it. Raises `SESpecPageUnreadable` (of `hscaffold.module.spec.exception`, exit code 2) when it cannot be read.\n   - `pages(self) -> List[SpecDocument]`: the documents that are no README.\n   - `readmes(self) -> List[SpecDocument]`: the others.\n   - `id_of(self, document: SpecDocument) -> Optional[str]`: the ID that starts the file name, in upper case: `uc-f4-03-x.md` gives `UC-F4-03`, `d29-x.md` gives `D29`. The owned form `<letters>-<f or t><digits>-<digits>` is read for any prefix, the form `<letters><digits>` only for the prefix of a kind with no owner. `None` otherwise, and for a README.\n   - `kind_of(self, document: SpecDocument) -> Optional[SpecKind]`: the kind of that ID, `None` when there is no ID or no such kind.\n   - `holders(self, spec_id: str) -> List[SpecDocument]`: the pages whose `id_of` is that text.\n   - `citation_pattern(self) -> str`: the pattern of an ID in a text, upper case only, built from `kinds`: `<PREFIX>-F<digits>-<n>` or `<PREFIX>-T<digits>-<n>` for a kind with an owner, `<PREFIX><n>` for one without, `<n>` having at least the kind's `digits`. No letter, digit, `_` or `-` touches it, and it is not followed by a dot and a digit.\n   - `document(self, path: Path) -> Optional[SpecDocument]`: the document of a path, compared once resolved.\n\n3. `src/hscaffold/module/spec/check/base.py`\n   `class StructuralCheck(ABC)`: `NAME: ClassVar[SpecCheckName]`; `__init__(self, logger: Optional[Logger] = None) -> None`.\n   - `_finding(self, document: SpecDocument, line: int, message: str) -> SpecFinding`, with `page=document.relative` and `check=self.NAME`.\n   - `@abstractmethod check(self, tree: SpecTree) -> List[SpecFinding]`.\n\nUsed: `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`, `SpecKind` of `hscaffold.model.spec.kind.kind`, `SpecKindCatalog(folder: Optional[Path] = None).kinds()` of `hscaffold.module.spec.page.kind.catalog`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the sections check and the flowcharts check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/check/structure/test_section.py",
      "tests/module/spec/check/structure/test_flowchart.py"
    ],
    "brief": "Write the tests, before the code, of `SpecSectionCheck` and `SpecFlowchartCheck`, exactly on the pinned interface, the messages included.\n\nSpecifications applied:\n- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`: one test per row of its examples.\n- BR-F4-07, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md`: one test per row of its examples that a check can judge.\n- D29, `docs/specs/06-decisions/product/d29-flowcharts-are-mandatory.md`.\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, steps 3 and 7, error flows 3a and 7a, criteria 2 and 6.\n\nCover for the sections: a clean page; a blank section, named with the line of its heading; a section holding only an HTML comment or only a sub-heading, which is blank; a section holding only a code block, which is not; a missing, a repeated, an added and a misplaced section; `None` with a reason; a page whose kind has no template, reported once; a README and a page with no ID, which are skipped.\n\nCover for the flowcharts: a clean use case and a clean flow; each diagram absent; an empty block and one holding only its keyword; `graph TD` and `flowchart TB`, both refused; `flowchart LR`, accepted; a section with no heading; a business rule with no diagram, which is fine.\n\nBuild the pages in `tmp_path` with one small private helper per test class that writes the files and returns the filled `SpecTree`. Assert page, line, check and message. No mocks, one `Test<Subject>` class per file.\n\nInterface (the tests and the code meet on it): Both classes subclass `StructuralCheck` of `hscaffold.module.spec.check.base` and have `check(self, tree: SpecTree) -> List[SpecFinding]`. They judge `tree.pages()` only, and give one finding per breach, in page then line order.\n\n1. `src/hscaffold/module/spec/check/structure/section.py`\n   `class SpecSectionCheck(StructuralCheck)`: `NAME = SpecCheckName.SECTIONS`; `__init__(self, templates: Dict[str, List[str]], logger: Optional[Logger] = None) -> None`. `templates` gives, per kind code (`uc`), the level-two headings of its template in order (`## Summary`).\n   - A page with no ID is skipped: the IDs check reports it.\n   - ID but no kind, or a kind with no entry in `templates`: one finding at `title_line`, `No template for its kind NFR. Add one, or rename the page.` with the letters that start the ID.\n   - Blank, at the heading: `\"## Why\" is blank. Write it, or \"None\" with a reason.` A body is blank when only blank lines, HTML comments and headings are left.\n   - Missing, at `title_line`: `\"## Why\" is missing. Add it in the order of the template.`\n   - Repeated, at each later heading: `\"## Why\" appears twice. Keep one.`\n   - Not in the template, at the heading: `\"## Notes\" is not in the template. Remove it, or add it to the template.`\n   - Misplaced, at the heading: `\"## Preconditions\" is out of order. Put it before \"## Main flow\".` It is reported for a heading that follows one the template puts after it, and names the first such heading of the page.\n\n2. `src/hscaffold/module/spec/check/structure/flowchart.py`\n   `class SpecFlowchartCheck(StructuralCheck)`: `NAME = SpecCheckName.FLOWCHARTS`; `KINDS: ClassVar[Tuple[str, ...]] = (\"uc\", \"fl\")`; `FLOWCHART = \"## Flowchart\"`; `SEQUENCE = \"## Sequence diagram\"`; `__init__(self, logger: Optional[Logger] = None) -> None`.\n   - The line is the section's heading, or `title_line` when the page has no such section.\n   - `No mermaid flowchart under \"## Flowchart\". Every use case and every flow needs one, starting \"flowchart TD\" or \"flowchart LR\".` unless one block of the section starts with one of the two and has at least one more line.\n   - `No mermaid sequenceDiagram under \"## Sequence diagram\". Every use case and every flow needs one.` unless one block of the section starts with `sequenceDiagram` and has at least one more line.\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `kind_of(document) -> Optional[SpecKind]`.\n- `SpecDocument` of `hscaffold.module.spec.check.document.document`: `relative`, `title_line`, `sections() -> List[Tuple[int, str, str]]` (line, heading, body), `diagrams(heading: str) -> List[List[str]]` (per mermaid block, its stripped lines without blanks and `%%` comments).\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "done_when": "Both files exist and `uv run ruff check tests/module/spec/check/structure/test_section.py tests/module/spec/check/structure/test_flowchart.py` passes. `uv run pytest` on them fails only because `hscaffold.module.spec.check` does not exist yet.",
    "interface": "Both classes subclass `StructuralCheck` of `hscaffold.module.spec.check.base` and have `check(self, tree: SpecTree) -> List[SpecFinding]`. They judge `tree.pages()` only, and give one finding per breach, in page then line order.\n\n1. `src/hscaffold/module/spec/check/structure/section.py`\n   `class SpecSectionCheck(StructuralCheck)`: `NAME = SpecCheckName.SECTIONS`; `__init__(self, templates: Dict[str, List[str]], logger: Optional[Logger] = None) -> None`. `templates` gives, per kind code (`uc`), the level-two headings of its template in order (`## Summary`).\n   - A page with no ID is skipped: the IDs check reports it.\n   - ID but no kind, or a kind with no entry in `templates`: one finding at `title_line`, `No template for its kind NFR. Add one, or rename the page.` with the letters that start the ID.\n   - Blank, at the heading: `\"## Why\" is blank. Write it, or \"None\" with a reason.` A body is blank when only blank lines, HTML comments and headings are left.\n   - Missing, at `title_line`: `\"## Why\" is missing. Add it in the order of the template.`\n   - Repeated, at each later heading: `\"## Why\" appears twice. Keep one.`\n   - Not in the template, at the heading: `\"## Notes\" is not in the template. Remove it, or add it to the template.`\n   - Misplaced, at the heading: `\"## Preconditions\" is out of order. Put it before \"## Main flow\".` It is reported for a heading that follows one the template puts after it, and names the first such heading of the page.\n\n2. `src/hscaffold/module/spec/check/structure/flowchart.py`\n   `class SpecFlowchartCheck(StructuralCheck)`: `NAME = SpecCheckName.FLOWCHARTS`; `KINDS: ClassVar[Tuple[str, ...]] = (\"uc\", \"fl\")`; `FLOWCHART = \"## Flowchart\"`; `SEQUENCE = \"## Sequence diagram\"`; `__init__(self, logger: Optional[Logger] = None) -> None`.\n   - The line is the section's heading, or `title_line` when the page has no such section.\n   - `No mermaid flowchart under \"## Flowchart\". Every use case and every flow needs one, starting \"flowchart TD\" or \"flowchart LR\".` unless one block of the section starts with one of the two and has at least one more line.\n   - `No mermaid sequenceDiagram under \"## Sequence diagram\". Every use case and every flow needs one.` unless one block of the section starts with `sequenceDiagram` and has at least one more line.\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `kind_of(document) -> Optional[SpecKind]`.\n- `SpecDocument` of `hscaffold.module.spec.check.document.document`: `relative`, `title_line`, `sections() -> List[Tuple[int, str, str]]` (line, heading, body), `diagrams(heading: str) -> List[List[str]]` (per mermaid block, its stripped lines without blanks and `%%` comments).\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the IDs check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/check/structure/test_id.py"
    ],
    "brief": "Write the tests, before the code, of `SpecIdCheck`, exactly on the pinned interface, the messages included.\n\nSpecifications applied:\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`: one page per item, a page with no ID fails, two items in one page fail, a README has no ID.\n- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`: two pages with one ID fail.\n- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`: the form of an ID, its folder, and a cited ID that resolves to no page.\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, step 4, criteria 3 and 4.\n\nCover: a clean tree with a functional page, a technical page, a decision in a sub-folder of its section, a question and a persona; a duplicate, reported on both files; an unresolved citation in a page and in a README, with its line and the ID as written; the same unresolved ID twice on one line (one finding) and on two lines (two findings); an ID in inline code or in a fence, which is no citation; a page with no ID; a title that holds another ID; a second `# ` heading with an ID; a page in the folder of another owner or of another kind; a number with too few digits; a page of an unknown kind, judged only for its title and for duplicates.\n\nBuild the pages in `tmp_path` with one small private helper that writes the files and returns the filled `SpecTree`. Assert page, line, check and message. No mocks, one `TestSpecIdCheck` class.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/spec/check/structure/id.py`\n`class SpecIdCheck(StructuralCheck)`, on `StructuralCheck` of `hscaffold.module.spec.check.base`: `NAME = SpecCheckName.IDS`; `__init__(self, logger: Optional[Logger] = None) -> None`; `check(self, tree: SpecTree) -> List[SpecFinding]`.\n\nFor each page of `tree.pages()`, at `title_line` unless said otherwise:\n- no ID: `No ID in the file name. Start it with the ID of the page.` Nothing but its citations is then judged;\n- the ID does not match `tree.citation_pattern()`, for a known kind: `The ID BR-F4-1 does not have the form of its kind.`;\n- the title exists and does not hold the ID: `The title does not hold BR-F4-01, the ID of the file name.` A page with no title is left to the navigation check;\n- each later `# ` heading that holds an ID, at its line: `A second item, BR-F4-02, is in this page. Give it a page of its own.`;\n- the page of a known kind is in the wrong folder: `BR-F4-01 is not in the folder of its kind and owner. Move it to 02-functional/f04-*/business-rules.` The right folder is `kind.section`, then for a kind with an owner a folder starting with the owner's letter in lower case, its number on two digits and a dash, then `kind.folder`. Deeper sub-folders are accepted. For a kind with no owner the message names `kind.section`;\n- other pages hold the same ID: `BR-F4-01 is also the ID of <relative paths of the others, joined with a comma and a space>. Give one of them a new ID.`, on every holder.\n\nFor every document, READMEs included: each ID that `document.matches(tree.citation_pattern())` gives and that `tree.holders` finds nowhere, once per line and ID: `BR-F9-99 resolves to no page.`\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `documents: List[SpecDocument]`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `kind_of(document) -> Optional[SpecKind]`, `holders(spec_id: str) -> List[SpecDocument]`, `citation_pattern() -> str`. Its default kinds are `uc`, `fl`, `br`, `e`, `s`, `req`, `i`, `d`, `q`, and `u` (prefix `U`, section `01-users/personas`, no owner, two digits).\n- `SpecDocument` of `hscaffold.module.spec.check.document.document`: `relative`, `title_line`, `title() -> Optional[str]`, `headings() -> List[Tuple[int, int, str]]` (line, level, text), `matches(pattern: str) -> List[Tuple[int, str]]`, which ignores code and HTML comments.\n- `SpecKind` of `hscaffold.model.spec.kind.kind`: `prefix`, `section`, `folder`, `owner: SpecOwnerKind`, `digits`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "done_when": "The file exists and `uv run ruff check tests/module/spec/check/structure/test_id.py` passes. `uv run pytest tests/module/spec/check/structure/test_id.py` fails only because `hscaffold.module.spec.check` does not exist yet.",
    "interface": "`src/hscaffold/module/spec/check/structure/id.py`\n`class SpecIdCheck(StructuralCheck)`, on `StructuralCheck` of `hscaffold.module.spec.check.base`: `NAME = SpecCheckName.IDS`; `__init__(self, logger: Optional[Logger] = None) -> None`; `check(self, tree: SpecTree) -> List[SpecFinding]`.\n\nFor each page of `tree.pages()`, at `title_line` unless said otherwise:\n- no ID: `No ID in the file name. Start it with the ID of the page.` Nothing but its citations is then judged;\n- the ID does not match `tree.citation_pattern()`, for a known kind: `The ID BR-F4-1 does not have the form of its kind.`;\n- the title exists and does not hold the ID: `The title does not hold BR-F4-01, the ID of the file name.` A page with no title is left to the navigation check;\n- each later `# ` heading that holds an ID, at its line: `A second item, BR-F4-02, is in this page. Give it a page of its own.`;\n- the page of a known kind is in the wrong folder: `BR-F4-01 is not in the folder of its kind and owner. Move it to 02-functional/f04-*/business-rules.` The right folder is `kind.section`, then for a kind with an owner a folder starting with the owner's letter in lower case, its number on two digits and a dash, then `kind.folder`. Deeper sub-folders are accepted. For a kind with no owner the message names `kind.section`;\n- other pages hold the same ID: `BR-F4-01 is also the ID of <relative paths of the others, joined with a comma and a space>. Give one of them a new ID.`, on every holder.\n\nFor every document, READMEs included: each ID that `document.matches(tree.citation_pattern())` gives and that `tree.holders` finds nowhere, once per line and ID: `BR-F9-99 resolves to no page.`\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `documents: List[SpecDocument]`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `kind_of(document) -> Optional[SpecKind]`, `holders(spec_id: str) -> List[SpecDocument]`, `citation_pattern() -> str`. Its default kinds are `uc`, `fl`, `br`, `e`, `s`, `req`, `i`, `d`, `q`, and `u` (prefix `U`, section `01-users/personas`, no owner, two digits).\n- `SpecDocument` of `hscaffold.module.spec.check.document.document`: `relative`, `title_line`, `title() -> Optional[str]`, `headings() -> List[Tuple[int, int, str]]` (line, level, text), `matches(pattern: str) -> List[Tuple[int, str]]`, which ignores code and HTML comments.\n- `SpecKind` of `hscaffold.model.spec.kind.kind`: `prefix`, `section`, `folder`, `owner: SpecOwnerKind`, `digits`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the links check and the navigation check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/check/structure/test_link.py",
      "tests/module/spec/check/structure/test_navigation.py"
    ],
    "brief": "Write the tests, before the code, of `SpecLinkCheck` and `SpecNavigationCheck`, exactly on the pinned interface, the messages included.\n\nSpecifications applied:\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, steps 5 and 6, error flow 5a, criteria 5 and 7.\n- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`: breadcrumb, footer, status and Contents row.\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.\n- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`, Exceptions: title, status line, breadcrumb and footer are checked as navigation.\n\nCover for the links: a missing file and a missing anchor, both reported with their lines; an anchor of the same page; an explicit HTML anchor; a link to a folder, to an image and to a file outside the specifications folder; an anchor of a Markdown file outside the tree; an anchor on a file that is not Markdown, not judged; a percent-encoded target; an anchor written with U+FE0F; `https:`, `mailto:`, `//host` and `/absolute` targets, left alone; a link in code, left alone; a broken link in a README.\n\nRemote links are never fetched: prove it with a local HTTP server on 127.0.0.1 that counts its requests, linked from a page, and assert that it got none.\n\nCover for the navigation: a clean page; each missing part on its own, with its line; a README with no breadcrumb and no footer, which is fine; a page absent from the Contents, reported on the README at the line of `## Contents`; a page linked in the README but outside its Contents, reported; a README with no Contents, reported at line 1; a page with no ID, named by its file name; a folder with no README, reported on the page.\n\nBuild the pages in `tmp_path` with one small private helper per test class that writes the files and returns the filled `SpecTree`. Assert page, line, check and message. No mocks, one `Test<Subject>` class per file.\n\nInterface (the tests and the code meet on it): Both classes subclass `StructuralCheck` of `hscaffold.module.spec.check.base`, with `__init__(self, logger: Optional[Logger] = None) -> None` and `check(self, tree: SpecTree) -> List[SpecFinding]`.\n\n1. `src/hscaffold/module/spec/check/structure/link.py`\n   `class SpecLinkCheck(StructuralCheck)`: `NAME = SpecCheckName.LINKS`.\n   - Judges the links of every document of `tree.documents`, READMEs included, at the line of the link.\n   - A target with a scheme (`https:`, `mailto:`), or starting with `/`, is left alone. Nothing is ever fetched.\n   - The path is percent-decoded and resolved from the folder of the document. Any file or folder that exists is accepted, inside the specifications folder or not. Otherwise: `<target as written> does not exist.`\n   - An anchor is judged on the page itself (`#x`) and on a `.md` file. It is percent-decoded, loses U+FE0F and must be in `SpecDocument.anchors()`. A `.md` file outside the tree is read once as a `SpecDocument`, and one that cannot be read counts as having no anchor. Otherwise: `The anchor #x of <path as written> does not exist.`, or `The anchor #x does not exist.` on the page itself.\n\n2. `src/hscaffold/module/spec/check/structure/navigation.py`\n   `class SpecNavigationCheck(StructuralCheck)`: `NAME = SpecCheckName.NAVIGATION`.\n   - For each page of `tree.pages()`, never for a README:\n     - line 1: `No breadcrumb. Start the page with the links from the home page down to its folder.`\n     - line 1: `No title. Write one \"# \" heading.`\n     - `title_line`: `No status line. Write \"**Status:**\" below the title.` when no line outside code starts with `**Status:**`;\n     - last line of the file: `No footer. End the page with a rule and a line that holds the up link.`\n   - For each page, the README of its folder must link it from its `## Contents` section. Otherwise one finding per page on that README, at the line of `## Contents`, or 1 when it has none: `BR-F4-08 is not in the Contents.`, with the file name in place of the ID for a page with no ID.\n   - A folder with no README: one finding on the page, line 1, `The folder has no README.md, so BR-F4-08 is in no Contents.`\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `documents`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `document(path: Path) -> Optional[SpecDocument]`.\n- `SpecDocument(path: Path, relative: str, text: str)` of `hscaffold.module.spec.check.document.document`: `path`, `relative`, `lines`, `masked`, `title_line`, `README = \"README.md\"`, `CONTENTS = \"## Contents\"`, `title() -> Optional[str]`, `sections() -> List[Tuple[int, str, str]]`, `links() -> List[Tuple[int, str]]` (line, target; code ignored), `anchors() -> Set[str]` (GitHub's anchors and HTML ids), `breadcrumb() -> Optional[str]`, `footer() -> Optional[str]`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "done_when": "Both files exist and `uv run ruff check tests/module/spec/check/structure/test_link.py tests/module/spec/check/structure/test_navigation.py` passes. `uv run pytest` on them fails only because `hscaffold.module.spec.check` does not exist yet.",
    "interface": "Both classes subclass `StructuralCheck` of `hscaffold.module.spec.check.base`, with `__init__(self, logger: Optional[Logger] = None) -> None` and `check(self, tree: SpecTree) -> List[SpecFinding]`.\n\n1. `src/hscaffold/module/spec/check/structure/link.py`\n   `class SpecLinkCheck(StructuralCheck)`: `NAME = SpecCheckName.LINKS`.\n   - Judges the links of every document of `tree.documents`, READMEs included, at the line of the link.\n   - A target with a scheme (`https:`, `mailto:`), or starting with `/`, is left alone. Nothing is ever fetched.\n   - The path is percent-decoded and resolved from the folder of the document. Any file or folder that exists is accepted, inside the specifications folder or not. Otherwise: `<target as written> does not exist.`\n   - An anchor is judged on the page itself (`#x`) and on a `.md` file. It is percent-decoded, loses U+FE0F and must be in `SpecDocument.anchors()`. A `.md` file outside the tree is read once as a `SpecDocument`, and one that cannot be read counts as having no anchor. Otherwise: `The anchor #x of <path as written> does not exist.`, or `The anchor #x does not exist.` on the page itself.\n\n2. `src/hscaffold/module/spec/check/structure/navigation.py`\n   `class SpecNavigationCheck(StructuralCheck)`: `NAME = SpecCheckName.NAVIGATION`.\n   - For each page of `tree.pages()`, never for a README:\n     - line 1: `No breadcrumb. Start the page with the links from the home page down to its folder.`\n     - line 1: `No title. Write one \"# \" heading.`\n     - `title_line`: `No status line. Write \"**Status:**\" below the title.` when no line outside code starts with `**Status:**`;\n     - last line of the file: `No footer. End the page with a rule and a line that holds the up link.`\n   - For each page, the README of its folder must link it from its `## Contents` section. Otherwise one finding per page on that README, at the line of `## Contents`, or 1 when it has none: `BR-F4-08 is not in the Contents.`, with the file name in place of the ID for a page with no ID.\n   - A folder with no README: one finding on the page, line 1, `The folder has no README.md, so BR-F4-08 is in no Contents.`\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `documents`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `document(path: Path) -> Optional[SpecDocument]`.\n- `SpecDocument(path: Path, relative: str, text: str)` of `hscaffold.module.spec.check.document.document`: `path`, `relative`, `lines`, `masked`, `title_line`, `README = \"README.md\"`, `CONTENTS = \"## Contents\"`, `title() -> Optional[str]`, `sections() -> List[Tuple[int, str, str]]`, `links() -> List[Tuple[int, str]]` (line, target; code ignored), `anchors() -> Set[str]` (GitHub's anchors and HTML ids), `breadcrumb() -> Optional[str]`, `footer() -> Optional[str]`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the specification check report",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/check/report/test_report.py"
    ],
    "brief": "Write the tests, before the code, of `SpecCheckReport`, exactly on the pinned interface.\n\nSpecifications applied:\n- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: the mock-up, the states Empty and Done, the non-interactive mode, the narrow terminals and the accessibility points. The questions, `--summary` and `--format json` are not delivered.\n- REQ-T09-07, `docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md`.\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, criterion 1.\n\nCover: plain mode with no finding prints nothing at all; plain mode with findings prints one line each, starting with `FAIL`, with no icon, no colour, no header and no summary; a plain terminal under 80 columns gives the page its own line; rich mode prints the header, one `FAIL` line per page however many findings it has, each finding, the counts in the fixed order with the zeros, and the result; rich mode with no finding; the singular of one breach in one page.\n\nMake a rich console as `tests/terminal/summary/conftest.py` does, with streams that say they are a terminal. For rich output, strip the ANSI codes and compare after `\" \".join(output.split())`, because the console wraps and collapses spaces. One `TestSpecCheckReport` class, no mocks.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/spec/check/report/report.py`\n`class SpecCheckReport`: `__init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None`.\n- `ORDER: ClassVar[Tuple[SpecCheckName, ...]]`: sections, ids, links, navigation, flowcharts.\n- `WIDTH_COLS_MIN: ClassVar[int] = 80`.\n- `write_report(self, folder: str, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None`. The findings come sorted and are printed in that order.\n\nPlain mode (`console.probe.is_plain()`):\n- no finding: nothing is written;\n- each finding on one line: `FAIL  <page>  line <line>  <check>  <message>`;\n- when `console.probe.width()` is known and under `WIDTH_COLS_MIN`: `FAIL  <page>`, then the finding line below.\n\nFinding line, in both modes: `f\"  line {line:<5}{check:<12}{message}\"`.\n\nRich mode:\n- header: `📚 Checking <folder>  <page_count> pages, <kind_count> kinds`, with the icon `console.theme.command_icon(\"spec\")`;\n- for each page with a breach, once: `❌ FAIL  <page>`, in the role `ThemeRole.ERROR`, then its finding lines;\n- with findings: `Checks   sections 1   ids 1   links 1   navigation 1   flowcharts 1` in `ORDER`, zeros included, then `❌ Result   FAIL: 5 breaches in 3 pages. Exit code 1.` (`1 breach in 1 page` in the singular);\n- with none: `✅ Result   ok: 214 pages, no breach. Exit code 0.`, in the role `ThemeRole.SUCCESS`.\n\nUsed:\n- `TerminalConsole(probe: Optional[ModeProbe] = None)` of `hscaffold.terminal.console.console`: `write(text: str) -> None` (no wrapping), `text(text: str, role: Optional[ThemeRole] = None) -> None` (wraps and collapses spaces), `probe`, `theme`.\n- `ModeProbe(environment, stdout, stdin)` of `hscaffold.terminal.mode.mode`: `is_plain() -> bool`, `width() -> Optional[int]`.\n- `LineKind`, `ThemeRole` of `hscaffold.terminal.theme.enums`; `console.theme.icon(LineKind.FAILED)` is `❌` and `icon(LineKind.DONE)` is `✅`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "done_when": "The file exists and `uv run ruff check tests/module/spec/check/report` passes. `uv run pytest tests/module/spec/check/report` fails only because `hscaffold.module.spec.check.report` does not exist yet.",
    "interface": "`src/hscaffold/module/spec/check/report/report.py`\n`class SpecCheckReport`: `__init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None`.\n- `ORDER: ClassVar[Tuple[SpecCheckName, ...]]`: sections, ids, links, navigation, flowcharts.\n- `WIDTH_COLS_MIN: ClassVar[int] = 80`.\n- `write_report(self, folder: str, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None`. The findings come sorted and are printed in that order.\n\nPlain mode (`console.probe.is_plain()`):\n- no finding: nothing is written;\n- each finding on one line: `FAIL  <page>  line <line>  <check>  <message>`;\n- when `console.probe.width()` is known and under `WIDTH_COLS_MIN`: `FAIL  <page>`, then the finding line below.\n\nFinding line, in both modes: `f\"  line {line:<5}{check:<12}{message}\"`.\n\nRich mode:\n- header: `📚 Checking <folder>  <page_count> pages, <kind_count> kinds`, with the icon `console.theme.command_icon(\"spec\")`;\n- for each page with a breach, once: `❌ FAIL  <page>`, in the role `ThemeRole.ERROR`, then its finding lines;\n- with findings: `Checks   sections 1   ids 1   links 1   navigation 1   flowcharts 1` in `ORDER`, zeros included, then `❌ Result   FAIL: 5 breaches in 3 pages. Exit code 1.` (`1 breach in 1 page` in the singular);\n- with none: `✅ Result   ok: 214 pages, no breach. Exit code 0.`, in the role `ThemeRole.SUCCESS`.\n\nUsed:\n- `TerminalConsole(probe: Optional[ModeProbe] = None)` of `hscaffold.terminal.console.console`: `write(text: str) -> None` (no wrapping), `text(text: str, role: Optional[ThemeRole] = None) -> None` (wraps and collapses spaces), `probe`, `theme`.\n- `ModeProbe(environment, stdout, stdin)` of `hscaffold.terminal.mode.mode`: `is_plain() -> bool`, `width() -> Optional[int]`.\n- `LineKind`, `ThemeRole` of `hscaffold.terminal.theme.enums`; `console.theme.icon(LineKind.FAILED)` is `❌` and `icon(LineKind.DONE)` is `✅`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the check flow, one per acceptance criterion, its shared base and its speed",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/test_flow.py",
      "tests/module/spec/check/helpers.py",
      "tests/module/spec/check/test_check.py",
      "tests/module/spec/check/test_speed.py"
    ],
    "brief": "Write the tests, before the code, of `SpecCheck`, the flow behind `hscaffold spec check`, and of `SpecFlow`, the base the three specification flows share, exactly on the pinned interface.\n\nSpecifications applied:\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`: the main flow, error flow 2c and criteria 1 to 7.\n- BR-F4-01 to BR-F4-03 and BR-F4-07: `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md`.\n- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`.\n- NFR-PERF-03, `docs/specs/05-non-functional/performance.md`.\n\n`helpers.py` holds one class `CheckProject`: a project in `tmp_path` with a `harness.yaml`, a home folder and a specifications folder whose pages all pass: one use case with both diagrams, two business rules, one decision, one persona, their READMEs with Contents, breadcrumbs, footers and status lines. Build the sections of each page from the shipped templates of `src/hscaffold/module/spec/template/pages/`, so that the pages follow them. `tests/module/spec/page/creation/helpers.py` shows the configuration text. Give it methods to write, replace and remove a page, to take a snapshot and to create the flow with a plain console.\n\n`test_check.py`, one `TestSpecCheck` class, one test per acceptance criterion 1 to 8 of `docs/tickets/T3.07/TICKET.md`, each through `check()` with the exit code and the printed line. Add: a tree just made by `SpecFolder.init` of `hscaffold.module.spec.folder.folder` passes; a project's template override changes the sections asked for; findings are sorted by page then line and two runs print the same text; the run changes no file; `modules.specs` false is refused; a folder outside the project is refused; a page that is not UTF-8 ends with exit code 2.\n\n`test_speed.py`, one `TestSpeed` class: 1,000 generated pages with links and citations are read and checked in under 15 seconds. That is the Proposed 10 seconds plus the 50 percent that the page's Measure allows before a failure: say so in the docstring.\n\n`test_flow.py`, one `TestSpecFlow` class, through a small concrete subclass: the default folder, the normalised folder (backslashes, trailing slash), each refused folder, and the module that is off.\n\nNo mocks and no `__init__.py`.\n\nInterface (the tests and the code meet on it): 1. `src/hscaffold/module/spec/flow.py`\n   `class SpecFlow(LifecycleFlow)`, the base of `SpecFolder`, `SpecPageCreation` and `SpecCheck`.\n   - `DEFAULT_FOLDER: ClassVar[str] = \"docs/specs\"`, `MODULE_KEY: ClassVar[str] = \"modules.specs\"`.\n   - `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. Calls `super().__init__(roots, AiToolScope.PROJECT, console)`. Attributes `root: Path` (the project root) and `folder: str`.\n   - `_normalised_folder(self, folder: str) -> str`: `/` separators and no trailing `/`. Raises `SESpecFolderInvalid` (exit code 2) when it is empty, absolute or has a `.` or `..` segment.\n   - `_spec_config(self) -> HarnessConfig`: raises `SELifecycleConfigRefused` when `harness.yaml` cannot be used, and `SESpecModuleOff` (exit code 1) when `modules.specs` is false.\n\n2. `src/hscaffold/module/spec/check/check.py`\n   `class SpecCheck(SpecFlow)`: `COMMAND: ClassVar[str] = \"spec check\"`, `FOLDER_KEY: ClassVar[str] = \"specs.folder\"`; `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`.\n   - `read(self) -> SpecTree`: normalises the folder and reads every page, with a progress line on a rich terminal only. Raises `SESpecFolderInvalid`, `SESpecFolderMissing` (exit code 2, cause `Cannot check: docs/specs does not exist, the folder of specs.folder.`, action `Run hscaffold spec init, or name another folder with --folder.`) and `SESpecPageUnreadable` (exit code 2).\n   - `findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]`: the findings of the five checks, sorted by page, line, check in report order (sections, ids, links, navigation, flowcharts) and message. The sections asked for are those of the project's template: its override under `.hscaffold/overrides/`, else the shipped one.\n   - `check(self) -> ExitCode`: reads the configuration, then the tree, prints the report, and returns `ExitCode.SUCCESS` with no finding and `ExitCode.FAILURE` with one or more. It writes no file.\n\nPlain output: nothing with no finding, else one line per finding, `FAIL  <page>  line <line>  <check>  <message>`, the page relative to the specifications folder with `/`.\n\nMessages a test may meet: `\"## Why\" is blank. Write it, or \"None\" with a reason.`; `BR-F4-01 is also the ID of <paths>. Give one of them a new ID.`; `BR-F9-99 resolves to no page.`; `<target> does not exist.`; `The anchor #x of <path> does not exist.`; `No breadcrumb. Start the page with the links from the home page down to its folder.`; `No footer. End the page with a rule and a line that holds the up link.`; `BR-F4-08 is not in the Contents.`; `No mermaid flowchart under \"## Flowchart\". Every use case and every flow needs one, starting \"flowchart TD\" or \"flowchart LR\".`; `No mermaid sequenceDiagram under \"## Sequence diagram\". Every use case and every flow needs one.`\n\nUsed: `ScopeRoots(project: Path, home: Path)` of `hscaffold.model.lifecycle.root.roots`, `HarnessConfig` of `hscaffold.model.config.harness.config.config`, `TerminalConsole` of `hscaffold.terminal.console.console`, `ExitCode` of `hscaffold.exception.enums`, `SpecFinding(page, line, check, message)` of `hscaffold.model.spec.check.finding.finding`, `SpecTree` of `hscaffold.module.spec.check.tree.tree` with `documents` and `pages()`, and the exceptions of `hscaffold.module.spec.exception`.",
    "done_when": "The four files exist and `uv run ruff check tests/module/spec/test_flow.py tests/module/spec/check` passes on them. `uv run pytest tests/module/spec/test_flow.py tests/module/spec/check/test_check.py tests/module/spec/check/test_speed.py -n 2` fails only because `hscaffold.module.spec.flow` and `hscaffold.module.spec.check` do not exist yet.",
    "interface": "1. `src/hscaffold/module/spec/flow.py`\n   `class SpecFlow(LifecycleFlow)`, the base of `SpecFolder`, `SpecPageCreation` and `SpecCheck`.\n   - `DEFAULT_FOLDER: ClassVar[str] = \"docs/specs\"`, `MODULE_KEY: ClassVar[str] = \"modules.specs\"`.\n   - `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. Calls `super().__init__(roots, AiToolScope.PROJECT, console)`. Attributes `root: Path` (the project root) and `folder: str`.\n   - `_normalised_folder(self, folder: str) -> str`: `/` separators and no trailing `/`. Raises `SESpecFolderInvalid` (exit code 2) when it is empty, absolute or has a `.` or `..` segment.\n   - `_spec_config(self) -> HarnessConfig`: raises `SELifecycleConfigRefused` when `harness.yaml` cannot be used, and `SESpecModuleOff` (exit code 1) when `modules.specs` is false.\n\n2. `src/hscaffold/module/spec/check/check.py`\n   `class SpecCheck(SpecFlow)`: `COMMAND: ClassVar[str] = \"spec check\"`, `FOLDER_KEY: ClassVar[str] = \"specs.folder\"`; `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`.\n   - `read(self) -> SpecTree`: normalises the folder and reads every page, with a progress line on a rich terminal only. Raises `SESpecFolderInvalid`, `SESpecFolderMissing` (exit code 2, cause `Cannot check: docs/specs does not exist, the folder of specs.folder.`, action `Run hscaffold spec init, or name another folder with --folder.`) and `SESpecPageUnreadable` (exit code 2).\n   - `findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]`: the findings of the five checks, sorted by page, line, check in report order (sections, ids, links, navigation, flowcharts) and message. The sections asked for are those of the project's template: its override under `.hscaffold/overrides/`, else the shipped one.\n   - `check(self) -> ExitCode`: reads the configuration, then the tree, prints the report, and returns `ExitCode.SUCCESS` with no finding and `ExitCode.FAILURE` with one or more. It writes no file.\n\nPlain output: nothing with no finding, else one line per finding, `FAIL  <page>  line <line>  <check>  <message>`, the page relative to the specifications folder with `/`.\n\nMessages a test may meet: `\"## Why\" is blank. Write it, or \"None\" with a reason.`; `BR-F4-01 is also the ID of <paths>. Give one of them a new ID.`; `BR-F9-99 resolves to no page.`; `<target> does not exist.`; `The anchor #x of <path> does not exist.`; `No breadcrumb. Start the page with the links from the home page down to its folder.`; `No footer. End the page with a rule and a line that holds the up link.`; `BR-F4-08 is not in the Contents.`; `No mermaid flowchart under \"## Flowchart\". Every use case and every flow needs one, starting \"flowchart TD\" or \"flowchart LR\".`; `No mermaid sequenceDiagram under \"## Sequence diagram\". Every use case and every flow needs one.`\n\nUsed: `ScopeRoots(project: Path, home: Path)` of `hscaffold.model.lifecycle.root.roots`, `HarnessConfig` of `hscaffold.model.config.harness.config.config`, `TerminalConsole` of `hscaffold.terminal.console.console`, `ExitCode` of `hscaffold.exception.enums`, `SpecFinding(page, line, check, message)` of `hscaffold.model.spec.check.finding.finding`, `SpecTree` of `hscaffold.module.spec.check.tree.tree` with `documents` and `pages()`, and the exceptions of `hscaffold.module.spec.exception`.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the hscaffold spec check command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/spec/test_check.py",
      "tests/command/spec/test_spec.py"
    ],
    "brief": "Write the tests, before the code, of the command class `SpecCheckCommand`, and extend `tests/command/spec/test_spec.py` for the new command of the `spec` group, exactly on the pinned interface.\n\nSpecifications applied:\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`: trigger, postconditions and error flow 2c.\n- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: exit codes 0, 1 and 2.\n- The repository layout, `docs/specs/03-technical/repository-layout.md`: `command/` holds no logic.\n\n`test_check.py`, one `TestSpecCheckCommand` class, runs the application the way `tests/command/spec/test_new.py` does (`HscaffoldCommand().application()` through `ErrorReport().guard`, plain environment, current folder and home set to `tmp_path`). Cover: a small clean tree exits 0 and prints nothing; a blank section exits 1 and prints the page and the line; a folder that does not exist exits 2 and prints `specs.folder`; `--folder` checks that folder; a missing `harness.yaml` exits 2; the pinned names and helps. The clean tree needs one business rule with the sections of `src/hscaffold/module/spec/template/pages/business-rule.md`, its breadcrumb, status line, footer and the READMEs that its links name.\n\n`test_spec.py`: keep every test, and add that the group holds `check` with its help and that `spec --help` lists it. No mocks.\n\nInterface (the tests and the code meet on it): 1. `src/hscaffold/command/spec/check.py`\n   `class SpecCheckCommand(LifecycleCommand)`, on `LifecycleCommand` of `hscaffold.command.lifecycle`.\n   - `NAME: ClassVar[str] = \"check\"`\n   - `HELP: ClassVar[str] = \"Check the specifications: sections, IDs, links, navigation and flowcharts.\"`\n   - `FOLDER_HELP: ClassVar[str] = \"Folder of the specifications, docs/specs when omitted.\"`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `callback(self) -> Callable[..., None]`: the bound `check` method.\n   - `check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecCheckCommand.FOLDER_HELP)] = None) -> None`: calls `SpecCheck(self._roots(), folder).check()` and leaves with its exit code through `self._leave(ctx, code)`.\n\n2. `src/hscaffold/command/spec/spec.py`\n   - `SpecCommand.add_to` also registers `SpecCheckCommand()` after `SpecNewCommand()`.\n   - `SpecCommand.HELP = \"Create and check the specifications folder and its pages.\"`\n\nUsed: `SpecCheck(roots: ScopeRoots, folder: Optional[str] = None)` of `hscaffold.module.spec.check.check`, with `check(self) -> ExitCode`. Plain output: nothing with no finding, else one line per finding, `FAIL  <page>  line <line>  <check>  <message>`. A missing folder raises `SESpecFolderMissing`, which prints `Cannot check: docs/specs does not exist, the folder of specs.folder.` and exits 2.",
    "done_when": "Both files exist and `uv run ruff check tests/command/spec` passes. `uv run pytest tests/command/spec -n 2` fails only because `hscaffold.command.spec.check` does not exist yet.",
    "interface": "1. `src/hscaffold/command/spec/check.py`\n   `class SpecCheckCommand(LifecycleCommand)`, on `LifecycleCommand` of `hscaffold.command.lifecycle`.\n   - `NAME: ClassVar[str] = \"check\"`\n   - `HELP: ClassVar[str] = \"Check the specifications: sections, IDs, links, navigation and flowcharts.\"`\n   - `FOLDER_HELP: ClassVar[str] = \"Folder of the specifications, docs/specs when omitted.\"`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `callback(self) -> Callable[..., None]`: the bound `check` method.\n   - `check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecCheckCommand.FOLDER_HELP)] = None) -> None`: calls `SpecCheck(self._roots(), folder).check()` and leaves with its exit code through `self._leave(ctx, code)`.\n\n2. `src/hscaffold/command/spec/spec.py`\n   - `SpecCommand.add_to` also registers `SpecCheckCommand()` after `SpecNewCommand()`.\n   - `SpecCommand.HELP = \"Create and check the specifications folder and its pages.\"`\n\nUsed: `SpecCheck(roots: ScopeRoots, folder: Optional[str] = None)` of `hscaffold.module.spec.check.check`, with `check(self) -> ExitCode`. Plain output: nothing with no finding, else one line per finding, `FAIL  <page>  line <line>  <check>  <message>`. A missing folder raises `SESpecFolderMissing`, which prints `Cannot check: docs/specs does not exist, the folder of specs.folder.` and exits 2.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "The specification finding model and the check names",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/spec/check/__init__.py",
      "src/hscaffold/model/spec/check/enums.py",
      "src/hscaffold/model/spec/check/finding/__init__.py",
      "src/hscaffold/model/spec/check/finding/finding.py",
      "src/hscaffold/model/spec/check/finding/exception/__init__.py",
      "src/hscaffold/model/spec/check/finding/exception/spec_finding_exceptions.py"
    ],
    "brief": "Write the Pydantic model `SpecFinding`, its enum and its exceptions, exactly on the pinned interface, until the tests of `tests/model/spec/check/` pass.\n\nSpecifications applied:\n- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: the columns of a finding. `coverage` and `gate` belong to T3.08 and are not added.\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`.\n- D37, `docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md`, and D38 on kebab-case values.\n\nFollow `src/hscaffold/model/spec/page/request.py` and `src/hscaffold/model/spec/kind/kind.py`: `model/` imports only `hscaffold.model` and `hscaffold.exception`, never logs and has no `@classmethod`. Each field has `Field(description=...)` and its own exception, raised with a cause and an action.\n\nInterface (the tests and the code meet on it): Package `hscaffold.model.spec.check`.\n\n1. `src/hscaffold/model/spec/check/enums.py`\n   - `@unique class SpecCheckName(StrEnum)`: `FLOWCHARTS = \"flowcharts\"`, `IDS = \"ids\"`, `LINKS = \"links\"`, `NAVIGATION = \"navigation\"`, `SECTIONS = \"sections\"`.\n\n2. `src/hscaffold/model/spec/check/finding/finding.py`\n   - `class SpecFinding(BaseModel)`, with `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True)`.\n   - `LINE_MIN: ClassVar[int] = 1`.\n   - `page: str`: the path relative to the specifications folder, with `/`. Stripped. Refused when it is no string, is empty, holds a backslash, starts with `/` or a drive letter, or has an empty, `.` or `..` segment.\n   - `line: int`: at least `LINE_MIN`. A `bool` is refused.\n   - `check: SpecCheckName`: the member or its value.\n   - `message: str`: stripped, not empty, on one line.\n   - No field has a default. Validators are `validate_page`, `validate_line`, `validate_check` and `validate_message`, all `mode=\"before\"`.\n\n3. `src/hscaffold/model/spec/check/finding/exception/spec_finding_exceptions.py`, re-exported by `hscaffold.model.spec.check.finding.exception` in a sorted `__all__`\n   - `SEInvalidSpecFindingException(SEInvalidModelException)`, then its subclasses `SESpecFindingInvalidCheck`, `SESpecFindingInvalidLine`, `SESpecFindingInvalidMessage`, `SESpecFindingInvalidPage`, each raised with `(cause: str, action: str)`.",
    "done_when": "`uv run pytest tests/model/spec/check -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/spec/check` and `uv run mypy src/hscaffold/model/spec/check` pass.",
    "interface": "Package `hscaffold.model.spec.check`.\n\n1. `src/hscaffold/model/spec/check/enums.py`\n   - `@unique class SpecCheckName(StrEnum)`: `FLOWCHARTS = \"flowcharts\"`, `IDS = \"ids\"`, `LINKS = \"links\"`, `NAVIGATION = \"navigation\"`, `SECTIONS = \"sections\"`.\n\n2. `src/hscaffold/model/spec/check/finding/finding.py`\n   - `class SpecFinding(BaseModel)`, with `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True)`.\n   - `LINE_MIN: ClassVar[int] = 1`.\n   - `page: str`: the path relative to the specifications folder, with `/`. Stripped. Refused when it is no string, is empty, holds a backslash, starts with `/` or a drive letter, or has an empty, `.` or `..` segment.\n   - `line: int`: at least `LINE_MIN`. A `bool` is refused.\n   - `check: SpecCheckName`: the member or its value.\n   - `message: str`: stripped, not empty, on one line.\n   - No field has a default. Validators are `validate_page`, `validate_line`, `validate_check` and `validate_message`, all `mode=\"before\"`.\n\n3. `src/hscaffold/model/spec/check/finding/exception/spec_finding_exceptions.py`, re-exported by `hscaffold.model.spec.check.finding.exception` in a sorted `__all__`\n   - `SEInvalidSpecFindingException(SEInvalidModelException)`, then its subclasses `SESpecFindingInvalidCheck`, `SESpecFindingInvalidLine`, `SESpecFindingInvalidMessage`, `SESpecFindingInvalidPage`, each raised with `(cause: str, action: str)`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Errors of the check in the SESpecError family",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K07"
    ],
    "files": [
      "src/hscaffold/module/spec/exception/spec_errors.py",
      "src/hscaffold/module/spec/exception/__init__.py"
    ],
    "brief": "Add two errors to the `SESpecError` family, and change none of the existing ones.\n\nSpecifications applied:\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, error flow 2c: a missing folder exits 2.\n- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: exit code 2 when the check could not run.\n\nKeep the base first and the others sorted by name, each with its docstring and its `EXIT_CODE` listed under `Attributes:`. Add both names to the imports and to the sorted `__all__` of the package. The base's docstring says the family covers creating the folder and its pages: add checking them.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/spec/exception/spec_errors.py`, re-exported by `hscaffold.module.spec.exception` in its sorted `__all__`:\n- `class SESpecFolderMissing(SESpecError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when the specifications folder to check does not exist.\n- `class SESpecPageUnreadable(SESpecError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when a page to check cannot be read as UTF-8 text.\nBoth are created with `(cause: str, action: str)`, as every `SEException`.",
    "done_when": "`uv run python -c \"from hscaffold.module.spec.exception import SESpecFolderMissing, SESpecPageUnreadable; assert SESpecFolderMissing.EXIT_CODE == 2 and SESpecPageUnreadable.EXIT_CODE == 2\"`, `uv run pytest tests/convention -n 2` and `uv run mypy src/hscaffold/module/spec/exception` pass.",
    "interface": "`src/hscaffold/module/spec/exception/spec_errors.py`, re-exported by `hscaffold.module.spec.exception` in its sorted `__all__`:\n- `class SESpecFolderMissing(SESpecError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when the specifications folder to check does not exist.\n- `class SESpecPageUnreadable(SESpecError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when a page to check cannot be read as UTF-8 text.\nBoth are created with `(cause: str, action: str)`, as every `SEException`.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "The shared base of the specification flows",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/module/spec/flow.py",
      "src/hscaffold/module/spec/folder/folder.py",
      "src/hscaffold/module/spec/page/creation.py"
    ],
    "brief": "Extract `SpecFlow`, the base of the specification flows, from the two flows that hold the same code twice, so that the check flow does not copy it a third time (AGENT.md, \"Similar logic is written once\").\n\nSpecifications applied:\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, step 2, whose flow will use the base.\n- The repository layout, `docs/specs/03-technical/repository-layout.md`.\n\nMove `DEFAULT_FOLDER`, `MODULE_KEY`, `_normalised_folder`, the read of `harness.yaml` with the refusal of a module that is off, and the attributes `root` and `folder` from `SpecFolder` and `SpecPageCreation` into `SpecFlow`. Both then subclass it and lose their copies. **Behaviour does not change**: same messages, same exceptions, same order of the refusals, same constructor signatures, and no existing test edited. `SpecFolder.init` and `SpecPageCreation.create_all` call `self._spec_config()` where they loaded the configuration. Keep each class's `Attributes:` and `Raises:` complete, and remove the imports left unused. Each class sets its own logger, and no logger goes to `super().__init__`.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/spec/flow.py`\n`class SpecFlow(LifecycleFlow)`, the base of `SpecFolder`, `SpecPageCreation` and `SpecCheck`.\n- `DEFAULT_FOLDER: ClassVar[str] = \"docs/specs\"`, `MODULE_KEY: ClassVar[str] = \"modules.specs\"`.\n- `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. Calls `super().__init__(roots, AiToolScope.PROJECT, console)`. Attributes `root: Path` (the project root) and `folder: str`.\n- `_normalised_folder(self, folder: str) -> str`: `/` separators and no trailing `/`. Raises `SESpecFolderInvalid` (exit code 2) when it is empty, absolute or has a `.` or `..` segment.\n- `_spec_config(self) -> HarnessConfig`: raises `SELifecycleConfigRefused` when `harness.yaml` cannot be used, and `SESpecModuleOff` (exit code 1) when `modules.specs` is false.\n\nUnchanged: `SpecFolder(roots, engine_version, folder=None, assume_yes=False, template_set=None, section_check=None, console=None, logger=None)` and `SpecPageCreation(roots, folder=None, lock_timeout_s=None, catalog=None, console=None, logger=None)`, now subclasses of `SpecFlow`, with the same public methods.",
    "done_when": "`uv run pytest tests/module/spec/test_flow.py tests/module/spec/folder tests/module/spec/page tests/command/spec/test_init.py tests/command/spec/test_new.py -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec` and `uv run mypy src/hscaffold/module/spec` pass, and `_normalised_folder` is defined once in `src/hscaffold/module/spec/`.",
    "interface": "`src/hscaffold/module/spec/flow.py`\n`class SpecFlow(LifecycleFlow)`, the base of `SpecFolder`, `SpecPageCreation` and `SpecCheck`.\n- `DEFAULT_FOLDER: ClassVar[str] = \"docs/specs\"`, `MODULE_KEY: ClassVar[str] = \"modules.specs\"`.\n- `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. Calls `super().__init__(roots, AiToolScope.PROJECT, console)`. Attributes `root: Path` (the project root) and `folder: str`.\n- `_normalised_folder(self, folder: str) -> str`: `/` separators and no trailing `/`. Raises `SESpecFolderInvalid` (exit code 2) when it is empty, absolute or has a `.` or `..` segment.\n- `_spec_config(self) -> HarnessConfig`: raises `SELifecycleConfigRefused` when `harness.yaml` cannot be used, and `SESpecModuleOff` (exit code 1) when `modules.specs` is false.\n\nUnchanged: `SpecFolder(roots, engine_version, folder=None, assume_yes=False, template_set=None, section_check=None, console=None, logger=None)` and `SpecPageCreation(roots, folder=None, lock_timeout_s=None, catalog=None, console=None, logger=None)`, now subclasses of `SpecFlow`, with the same public methods.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The parsed document, the specification tree and the base of the checks",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/check/__init__.py",
      "src/hscaffold/module/spec/check/base.py",
      "src/hscaffold/module/spec/check/document/__init__.py",
      "src/hscaffold/module/spec/check/document/document.py",
      "src/hscaffold/module/spec/check/tree/__init__.py",
      "src/hscaffold/module/spec/check/tree/tree.py",
      "src/hscaffold/module/spec/check/tree/kinds.yaml",
      "src/hscaffold/module/spec/check/structure/__init__.py"
    ],
    "brief": "Write `SpecDocument`, `SpecTree` and `StructuralCheck`, exactly on the pinned interface, until their tests pass. The other checks are built on them.\n\nSpecifications applied:\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, steps 2 to 6.\n- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`.\n- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`: personas have the IDs `U<nn>`.\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.\n- NFR-PERF-03, `docs/specs/05-non-functional/performance.md`: 1,000 pages in under 10 seconds. Parse each document once and keep what is computed, index the documents by ID and by resolved path, and compile each pattern once.\n\n`kinds.yaml` has the shape of `src/hscaffold/module/spec/page/kind/kinds.yaml` and holds one kind: code `u`, prefix `U`, template `persona`, icon `🧑`, section `01-users/personas`, folder null, owner none, digits 2. It is apart because `hscaffold spec new` creates no persona: do not add the kind to the catalogue of `page/kind/`. Read both with `SpecKindCatalog`.\n\nReuse `PageTemplateSource.TEMPLATES_FOLDER`, `RetiredIdRecord.FILE_NAME`, and the constants of `SpecPageNavigation` (`SEPARATOR`, `RULE`) rather than writing them again. Create `structure/__init__.py` empty: other tasks add the checks there. Never log the content of a page, only paths and counts. A method that runs for every page or every line carries the `Notes:` bullet `- Runs for every event: ...` of AGENT.md, \"Logging\", instead of a log.\n\nInterface (the tests and the code meet on it): Every class takes `logger: Optional[Logger] = None` as its last argument.\n\n1. `src/hscaffold/module/spec/check/document/document.py`\n   `class SpecDocument`: `__init__(self, path: Path, relative: str, text: str, logger: Optional[Logger] = None) -> None`.\n   - Attributes: `path`, `relative` (relative to the specifications folder, with `/`), `lines: List[str]` (without endings), `masked: str` (the text with code fences, inline code and HTML comments replaced by spaces, line breaks and length kept).\n   - ClassVars: `README = \"README.md\"`, `CONTENTS = \"## Contents\"`.\n   - Every line number starts at 1.\n   - `@property is_readme -> bool`: the file name is `README`.\n   - `@property title_line -> int`: the line of the first `# ` heading, 1 when there is none.\n   - `title(self) -> Optional[str]`: the text of that heading without `# `, stripped.\n   - `headings(self) -> List[Tuple[int, int, str]]`: line, level and text of each heading outside code.\n   - `sections(self) -> List[Tuple[int, str, str]]`: for each level-two heading, its line, the heading as written and right-stripped (`## Why`), and its raw body up to the next heading of level one or two, or up to the footer.\n   - `links(self) -> List[Tuple[int, str]]`: line and target as written (no title, no angle brackets) of every inline link, image and reference definition outside code. Footnotes are left out.\n   - `matches(self, pattern: str) -> List[Tuple[int, str]]`: line and whole text of each match of a pattern in `masked`.\n   - `anchors(self) -> Set[str]`: GitHub's anchor of each heading, plus the `id` and `name` of HTML anchors. GitHub's anchor: links become their label, backticks go, lower case, every character that is no letter, digit, `_`, space or `-` goes (icons and U+FE0F included), each space becomes `-` with no stripping, and a repeated one gets `-1`, `-2`. `# 📏 BR-F4-01 One` gives `-br-f4-01-one`.\n   - `diagrams(self, heading: str) -> List[List[str]]`: for each ```` ```mermaid ```` block of that section, its stripped lines, blank ones and those starting `%%` left out.\n   - `breadcrumb(self) -> Optional[str]`: the first non-blank line, when it comes before the title, holds ` › ` and at least one link; else `None`.\n   - `footer(self) -> Optional[str]`: the last non-blank line, when the non-blank line before it is `---` and it holds `⬆️`; else `None`.\n\n2. `src/hscaffold/module/spec/check/tree/tree.py`\n   `class SpecTree`: `__init__(self, folder: Path, kinds: Optional[List[SpecKind]] = None, logger: Optional[Logger] = None) -> None`.\n   - Attributes: `folder`, `kinds` (by default the kinds of `SpecKindCatalog()` followed by those of the `kinds.yaml` beside this file, which holds the persona kind `u`), `documents: List[SpecDocument]`, empty at first.\n   - `paths(self) -> List[Path]`: every `.md` file below the folder, sorted by relative path with `/`, but those below `_templates/`, those named `ids.md` and those below a folder whose name starts with a dot.\n   - `add(self, path: Path) -> SpecDocument`: reads one UTF-8 file and adds it. Raises `SESpecPageUnreadable` (of `hscaffold.module.spec.exception`, exit code 2) when it cannot be read.\n   - `pages(self) -> List[SpecDocument]`: the documents that are no README.\n   - `readmes(self) -> List[SpecDocument]`: the others.\n   - `id_of(self, document: SpecDocument) -> Optional[str]`: the ID that starts the file name, in upper case: `uc-f4-03-x.md` gives `UC-F4-03`, `d29-x.md` gives `D29`. The owned form `<letters>-<f or t><digits>-<digits>` is read for any prefix, the form `<letters><digits>` only for the prefix of a kind with no owner. `None` otherwise, and for a README.\n   - `kind_of(self, document: SpecDocument) -> Optional[SpecKind]`: the kind of that ID, `None` when there is no ID or no such kind.\n   - `holders(self, spec_id: str) -> List[SpecDocument]`: the pages whose `id_of` is that text.\n   - `citation_pattern(self) -> str`: the pattern of an ID in a text, upper case only, built from `kinds`: `<PREFIX>-F<digits>-<n>` or `<PREFIX>-T<digits>-<n>` for a kind with an owner, `<PREFIX><n>` for one without, `<n>` having at least the kind's `digits`. No letter, digit, `_` or `-` touches it, and it is not followed by a dot and a digit.\n   - `document(self, path: Path) -> Optional[SpecDocument]`: the document of a path, compared once resolved.\n\n3. `src/hscaffold/module/spec/check/base.py`\n   `class StructuralCheck(ABC)`: `NAME: ClassVar[SpecCheckName]`; `__init__(self, logger: Optional[Logger] = None) -> None`.\n   - `_finding(self, document: SpecDocument, line: int, message: str) -> SpecFinding`, with `page=document.relative` and `check=self.NAME`.\n   - `@abstractmethod check(self, tree: SpecTree) -> List[SpecFinding]`.\n\nUsed: `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`, `SpecKind` of `hscaffold.model.spec.kind.kind`, `SpecKindCatalog(folder: Optional[Path] = None).kinds()` of `hscaffold.module.spec.page.kind.catalog`.",
    "done_when": "`uv run pytest tests/module/spec/check/document tests/module/spec/check/tree tests/module/spec/check/test_base.py -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/check` and `uv run mypy src/hscaffold/module/spec/check` pass.",
    "interface": "Every class takes `logger: Optional[Logger] = None` as its last argument.\n\n1. `src/hscaffold/module/spec/check/document/document.py`\n   `class SpecDocument`: `__init__(self, path: Path, relative: str, text: str, logger: Optional[Logger] = None) -> None`.\n   - Attributes: `path`, `relative` (relative to the specifications folder, with `/`), `lines: List[str]` (without endings), `masked: str` (the text with code fences, inline code and HTML comments replaced by spaces, line breaks and length kept).\n   - ClassVars: `README = \"README.md\"`, `CONTENTS = \"## Contents\"`.\n   - Every line number starts at 1.\n   - `@property is_readme -> bool`: the file name is `README`.\n   - `@property title_line -> int`: the line of the first `# ` heading, 1 when there is none.\n   - `title(self) -> Optional[str]`: the text of that heading without `# `, stripped.\n   - `headings(self) -> List[Tuple[int, int, str]]`: line, level and text of each heading outside code.\n   - `sections(self) -> List[Tuple[int, str, str]]`: for each level-two heading, its line, the heading as written and right-stripped (`## Why`), and its raw body up to the next heading of level one or two, or up to the footer.\n   - `links(self) -> List[Tuple[int, str]]`: line and target as written (no title, no angle brackets) of every inline link, image and reference definition outside code. Footnotes are left out.\n   - `matches(self, pattern: str) -> List[Tuple[int, str]]`: line and whole text of each match of a pattern in `masked`.\n   - `anchors(self) -> Set[str]`: GitHub's anchor of each heading, plus the `id` and `name` of HTML anchors. GitHub's anchor: links become their label, backticks go, lower case, every character that is no letter, digit, `_`, space or `-` goes (icons and U+FE0F included), each space becomes `-` with no stripping, and a repeated one gets `-1`, `-2`. `# 📏 BR-F4-01 One` gives `-br-f4-01-one`.\n   - `diagrams(self, heading: str) -> List[List[str]]`: for each ```` ```mermaid ```` block of that section, its stripped lines, blank ones and those starting `%%` left out.\n   - `breadcrumb(self) -> Optional[str]`: the first non-blank line, when it comes before the title, holds ` › ` and at least one link; else `None`.\n   - `footer(self) -> Optional[str]`: the last non-blank line, when the non-blank line before it is `---` and it holds `⬆️`; else `None`.\n\n2. `src/hscaffold/module/spec/check/tree/tree.py`\n   `class SpecTree`: `__init__(self, folder: Path, kinds: Optional[List[SpecKind]] = None, logger: Optional[Logger] = None) -> None`.\n   - Attributes: `folder`, `kinds` (by default the kinds of `SpecKindCatalog()` followed by those of the `kinds.yaml` beside this file, which holds the persona kind `u`), `documents: List[SpecDocument]`, empty at first.\n   - `paths(self) -> List[Path]`: every `.md` file below the folder, sorted by relative path with `/`, but those below `_templates/`, those named `ids.md` and those below a folder whose name starts with a dot.\n   - `add(self, path: Path) -> SpecDocument`: reads one UTF-8 file and adds it. Raises `SESpecPageUnreadable` (of `hscaffold.module.spec.exception`, exit code 2) when it cannot be read.\n   - `pages(self) -> List[SpecDocument]`: the documents that are no README.\n   - `readmes(self) -> List[SpecDocument]`: the others.\n   - `id_of(self, document: SpecDocument) -> Optional[str]`: the ID that starts the file name, in upper case: `uc-f4-03-x.md` gives `UC-F4-03`, `d29-x.md` gives `D29`. The owned form `<letters>-<f or t><digits>-<digits>` is read for any prefix, the form `<letters><digits>` only for the prefix of a kind with no owner. `None` otherwise, and for a README.\n   - `kind_of(self, document: SpecDocument) -> Optional[SpecKind]`: the kind of that ID, `None` when there is no ID or no such kind.\n   - `holders(self, spec_id: str) -> List[SpecDocument]`: the pages whose `id_of` is that text.\n   - `citation_pattern(self) -> str`: the pattern of an ID in a text, upper case only, built from `kinds`: `<PREFIX>-F<digits>-<n>` or `<PREFIX>-T<digits>-<n>` for a kind with an owner, `<PREFIX><n>` for one without, `<n>` having at least the kind's `digits`. No letter, digit, `_` or `-` touches it, and it is not followed by a dot and a digit.\n   - `document(self, path: Path) -> Optional[SpecDocument]`: the document of a path, compared once resolved.\n\n3. `src/hscaffold/module/spec/check/base.py`\n   `class StructuralCheck(ABC)`: `NAME: ClassVar[SpecCheckName]`; `__init__(self, logger: Optional[Logger] = None) -> None`.\n   - `_finding(self, document: SpecDocument, line: int, message: str) -> SpecFinding`, with `page=document.relative` and `check=self.NAME`.\n   - `@abstractmethod check(self, tree: SpecTree) -> List[SpecFinding]`.\n\nUsed: `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`, `SpecKind` of `hscaffold.model.spec.kind.kind`, `SpecKindCatalog(folder: Optional[Path] = None).kinds()` of `hscaffold.module.spec.page.kind.catalog`.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "The sections check and the flowcharts check",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/spec/check/structure/section.py",
      "src/hscaffold/module/spec/check/structure/flowchart.py"
    ],
    "brief": "Write `SpecSectionCheck` and `SpecFlowchartCheck`, exactly on the pinned interface, until their tests pass.\n\nSpecifications applied:\n- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`: extra sections are refused (Proposed there).\n- BR-F4-07, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md`: not configurable, and only the presence and the opening keyword of each block are proved.\n- D29, `docs/specs/06-decisions/product/d29-flowcharts-are-mandatory.md`.\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, steps 3 and 7, error flows 3a and 7a.\n\nOne finding per breach: a misplaced section is not also reported as missing, and a repeated one is judged for its order on its first heading only. Log the number of findings at `INFO` and never the text of a page.\n\nInterface (the tests and the code meet on it): Both classes subclass `StructuralCheck` of `hscaffold.module.spec.check.base` and have `check(self, tree: SpecTree) -> List[SpecFinding]`. They judge `tree.pages()` only, and give one finding per breach, in page then line order.\n\n1. `src/hscaffold/module/spec/check/structure/section.py`\n   `class SpecSectionCheck(StructuralCheck)`: `NAME = SpecCheckName.SECTIONS`; `__init__(self, templates: Dict[str, List[str]], logger: Optional[Logger] = None) -> None`. `templates` gives, per kind code (`uc`), the level-two headings of its template in order (`## Summary`).\n   - A page with no ID is skipped: the IDs check reports it.\n   - ID but no kind, or a kind with no entry in `templates`: one finding at `title_line`, `No template for its kind NFR. Add one, or rename the page.` with the letters that start the ID.\n   - Blank, at the heading: `\"## Why\" is blank. Write it, or \"None\" with a reason.` A body is blank when only blank lines, HTML comments and headings are left.\n   - Missing, at `title_line`: `\"## Why\" is missing. Add it in the order of the template.`\n   - Repeated, at each later heading: `\"## Why\" appears twice. Keep one.`\n   - Not in the template, at the heading: `\"## Notes\" is not in the template. Remove it, or add it to the template.`\n   - Misplaced, at the heading: `\"## Preconditions\" is out of order. Put it before \"## Main flow\".` It is reported for a heading that follows one the template puts after it, and names the first such heading of the page.\n\n2. `src/hscaffold/module/spec/check/structure/flowchart.py`\n   `class SpecFlowchartCheck(StructuralCheck)`: `NAME = SpecCheckName.FLOWCHARTS`; `KINDS: ClassVar[Tuple[str, ...]] = (\"uc\", \"fl\")`; `FLOWCHART = \"## Flowchart\"`; `SEQUENCE = \"## Sequence diagram\"`; `__init__(self, logger: Optional[Logger] = None) -> None`.\n   - The line is the section's heading, or `title_line` when the page has no such section.\n   - `No mermaid flowchart under \"## Flowchart\". Every use case and every flow needs one, starting \"flowchart TD\" or \"flowchart LR\".` unless one block of the section starts with one of the two and has at least one more line.\n   - `No mermaid sequenceDiagram under \"## Sequence diagram\". Every use case and every flow needs one.` unless one block of the section starts with `sequenceDiagram` and has at least one more line.\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `kind_of(document) -> Optional[SpecKind]`.\n- `SpecDocument` of `hscaffold.module.spec.check.document.document`: `relative`, `title_line`, `sections() -> List[Tuple[int, str, str]]` (line, heading, body), `diagrams(heading: str) -> List[List[str]]` (per mermaid block, its stripped lines without blanks and `%%` comments).\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "done_when": "`uv run pytest tests/module/spec/check/structure/test_section.py tests/module/spec/check/structure/test_flowchart.py -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on both files pass.",
    "interface": "Both classes subclass `StructuralCheck` of `hscaffold.module.spec.check.base` and have `check(self, tree: SpecTree) -> List[SpecFinding]`. They judge `tree.pages()` only, and give one finding per breach, in page then line order.\n\n1. `src/hscaffold/module/spec/check/structure/section.py`\n   `class SpecSectionCheck(StructuralCheck)`: `NAME = SpecCheckName.SECTIONS`; `__init__(self, templates: Dict[str, List[str]], logger: Optional[Logger] = None) -> None`. `templates` gives, per kind code (`uc`), the level-two headings of its template in order (`## Summary`).\n   - A page with no ID is skipped: the IDs check reports it.\n   - ID but no kind, or a kind with no entry in `templates`: one finding at `title_line`, `No template for its kind NFR. Add one, or rename the page.` with the letters that start the ID.\n   - Blank, at the heading: `\"## Why\" is blank. Write it, or \"None\" with a reason.` A body is blank when only blank lines, HTML comments and headings are left.\n   - Missing, at `title_line`: `\"## Why\" is missing. Add it in the order of the template.`\n   - Repeated, at each later heading: `\"## Why\" appears twice. Keep one.`\n   - Not in the template, at the heading: `\"## Notes\" is not in the template. Remove it, or add it to the template.`\n   - Misplaced, at the heading: `\"## Preconditions\" is out of order. Put it before \"## Main flow\".` It is reported for a heading that follows one the template puts after it, and names the first such heading of the page.\n\n2. `src/hscaffold/module/spec/check/structure/flowchart.py`\n   `class SpecFlowchartCheck(StructuralCheck)`: `NAME = SpecCheckName.FLOWCHARTS`; `KINDS: ClassVar[Tuple[str, ...]] = (\"uc\", \"fl\")`; `FLOWCHART = \"## Flowchart\"`; `SEQUENCE = \"## Sequence diagram\"`; `__init__(self, logger: Optional[Logger] = None) -> None`.\n   - The line is the section's heading, or `title_line` when the page has no such section.\n   - `No mermaid flowchart under \"## Flowchart\". Every use case and every flow needs one, starting \"flowchart TD\" or \"flowchart LR\".` unless one block of the section starts with one of the two and has at least one more line.\n   - `No mermaid sequenceDiagram under \"## Sequence diagram\". Every use case and every flow needs one.` unless one block of the section starts with `sequenceDiagram` and has at least one more line.\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `kind_of(document) -> Optional[SpecKind]`.\n- `SpecDocument` of `hscaffold.module.spec.check.document.document`: `relative`, `title_line`, `sections() -> List[Tuple[int, str, str]]` (line, heading, body), `diagrams(heading: str) -> List[List[str]]` (per mermaid block, its stripped lines without blanks and `%%` comments).\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "The IDs check",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/spec/check/structure/id.py"
    ],
    "brief": "Write `SpecIdCheck`, exactly on the pinned interface, until its tests pass.\n\nSpecifications applied:\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.\n- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`.\n- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`.\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, step 4.\n\nA `match` on `SpecOwnerKind` decides the expected folder. Split the work into one helper per question (the name, the title, the folder, the duplicates, the citations), so that each stays short. Log the number of findings at `INFO` and never the text of a page.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/spec/check/structure/id.py`\n`class SpecIdCheck(StructuralCheck)`, on `StructuralCheck` of `hscaffold.module.spec.check.base`: `NAME = SpecCheckName.IDS`; `__init__(self, logger: Optional[Logger] = None) -> None`; `check(self, tree: SpecTree) -> List[SpecFinding]`.\n\nFor each page of `tree.pages()`, at `title_line` unless said otherwise:\n- no ID: `No ID in the file name. Start it with the ID of the page.` Nothing but its citations is then judged;\n- the ID does not match `tree.citation_pattern()`, for a known kind: `The ID BR-F4-1 does not have the form of its kind.`;\n- the title exists and does not hold the ID: `The title does not hold BR-F4-01, the ID of the file name.` A page with no title is left to the navigation check;\n- each later `# ` heading that holds an ID, at its line: `A second item, BR-F4-02, is in this page. Give it a page of its own.`;\n- the page of a known kind is in the wrong folder: `BR-F4-01 is not in the folder of its kind and owner. Move it to 02-functional/f04-*/business-rules.` The right folder is `kind.section`, then for a kind with an owner a folder starting with the owner's letter in lower case, its number on two digits and a dash, then `kind.folder`. Deeper sub-folders are accepted. For a kind with no owner the message names `kind.section`;\n- other pages hold the same ID: `BR-F4-01 is also the ID of <relative paths of the others, joined with a comma and a space>. Give one of them a new ID.`, on every holder.\n\nFor every document, READMEs included: each ID that `document.matches(tree.citation_pattern())` gives and that `tree.holders` finds nowhere, once per line and ID: `BR-F9-99 resolves to no page.`\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `documents: List[SpecDocument]`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `kind_of(document) -> Optional[SpecKind]`, `holders(spec_id: str) -> List[SpecDocument]`, `citation_pattern() -> str`. Its default kinds are `uc`, `fl`, `br`, `e`, `s`, `req`, `i`, `d`, `q`, and `u` (prefix `U`, section `01-users/personas`, no owner, two digits).\n- `SpecDocument` of `hscaffold.module.spec.check.document.document`: `relative`, `title_line`, `title() -> Optional[str]`, `headings() -> List[Tuple[int, int, str]]` (line, level, text), `matches(pattern: str) -> List[Tuple[int, str]]`, which ignores code and HTML comments.\n- `SpecKind` of `hscaffold.model.spec.kind.kind`: `prefix`, `section`, `folder`, `owner: SpecOwnerKind`, `digits`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "done_when": "`uv run pytest tests/module/spec/check/structure/test_id.py -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on `src/hscaffold/module/spec/check/structure/id.py` pass.",
    "interface": "`src/hscaffold/module/spec/check/structure/id.py`\n`class SpecIdCheck(StructuralCheck)`, on `StructuralCheck` of `hscaffold.module.spec.check.base`: `NAME = SpecCheckName.IDS`; `__init__(self, logger: Optional[Logger] = None) -> None`; `check(self, tree: SpecTree) -> List[SpecFinding]`.\n\nFor each page of `tree.pages()`, at `title_line` unless said otherwise:\n- no ID: `No ID in the file name. Start it with the ID of the page.` Nothing but its citations is then judged;\n- the ID does not match `tree.citation_pattern()`, for a known kind: `The ID BR-F4-1 does not have the form of its kind.`;\n- the title exists and does not hold the ID: `The title does not hold BR-F4-01, the ID of the file name.` A page with no title is left to the navigation check;\n- each later `# ` heading that holds an ID, at its line: `A second item, BR-F4-02, is in this page. Give it a page of its own.`;\n- the page of a known kind is in the wrong folder: `BR-F4-01 is not in the folder of its kind and owner. Move it to 02-functional/f04-*/business-rules.` The right folder is `kind.section`, then for a kind with an owner a folder starting with the owner's letter in lower case, its number on two digits and a dash, then `kind.folder`. Deeper sub-folders are accepted. For a kind with no owner the message names `kind.section`;\n- other pages hold the same ID: `BR-F4-01 is also the ID of <relative paths of the others, joined with a comma and a space>. Give one of them a new ID.`, on every holder.\n\nFor every document, READMEs included: each ID that `document.matches(tree.citation_pattern())` gives and that `tree.holders` finds nowhere, once per line and ID: `BR-F9-99 resolves to no page.`\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `documents: List[SpecDocument]`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `kind_of(document) -> Optional[SpecKind]`, `holders(spec_id: str) -> List[SpecDocument]`, `citation_pattern() -> str`. Its default kinds are `uc`, `fl`, `br`, `e`, `s`, `req`, `i`, `d`, `q`, and `u` (prefix `U`, section `01-users/personas`, no owner, two digits).\n- `SpecDocument` of `hscaffold.module.spec.check.document.document`: `relative`, `title_line`, `title() -> Optional[str]`, `headings() -> List[Tuple[int, int, str]]` (line, level, text), `matches(pattern: str) -> List[Tuple[int, str]]`, which ignores code and HTML comments.\n- `SpecKind` of `hscaffold.model.spec.kind.kind`: `prefix`, `section`, `folder`, `owner: SpecOwnerKind`, `digits`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "The links check and the navigation check",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/spec/check/structure/link.py",
      "src/hscaffold/module/spec/check/structure/navigation.py"
    ],
    "brief": "Write `SpecLinkCheck` and `SpecNavigationCheck`, exactly on the pinned interface, until their tests pass.\n\nSpecifications applied:\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, steps 5 and 6, error flow 5a: the check needs no network, so import no network library.\n- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`.\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`: a README is no item.\n- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`, Exceptions.\n- NFR-PERF-03, `docs/specs/05-non-functional/performance.md`: ask the file system once per resolved target and keep the answer, since thousands of links name the same pages.\n\nThe Contents is judged by its links and not by its ID column, because some READMEs of this repository leave that column empty. Reuse `PageTemplateSource.STATUS_PREFIX` for the status line. Log the number of findings at `INFO`, and at `WARNING` a Markdown file outside the tree that cannot be read.\n\nInterface (the tests and the code meet on it): Both classes subclass `StructuralCheck` of `hscaffold.module.spec.check.base`, with `__init__(self, logger: Optional[Logger] = None) -> None` and `check(self, tree: SpecTree) -> List[SpecFinding]`.\n\n1. `src/hscaffold/module/spec/check/structure/link.py`\n   `class SpecLinkCheck(StructuralCheck)`: `NAME = SpecCheckName.LINKS`.\n   - Judges the links of every document of `tree.documents`, READMEs included, at the line of the link.\n   - A target with a scheme (`https:`, `mailto:`), or starting with `/`, is left alone. Nothing is ever fetched.\n   - The path is percent-decoded and resolved from the folder of the document. Any file or folder that exists is accepted, inside the specifications folder or not. Otherwise: `<target as written> does not exist.`\n   - An anchor is judged on the page itself (`#x`) and on a `.md` file. It is percent-decoded, loses U+FE0F and must be in `SpecDocument.anchors()`. A `.md` file outside the tree is read once as a `SpecDocument`, and one that cannot be read counts as having no anchor. Otherwise: `The anchor #x of <path as written> does not exist.`, or `The anchor #x does not exist.` on the page itself.\n\n2. `src/hscaffold/module/spec/check/structure/navigation.py`\n   `class SpecNavigationCheck(StructuralCheck)`: `NAME = SpecCheckName.NAVIGATION`.\n   - For each page of `tree.pages()`, never for a README:\n     - line 1: `No breadcrumb. Start the page with the links from the home page down to its folder.`\n     - line 1: `No title. Write one \"# \" heading.`\n     - `title_line`: `No status line. Write \"**Status:**\" below the title.` when no line outside code starts with `**Status:**`;\n     - last line of the file: `No footer. End the page with a rule and a line that holds the up link.`\n   - For each page, the README of its folder must link it from its `## Contents` section. Otherwise one finding per page on that README, at the line of `## Contents`, or 1 when it has none: `BR-F4-08 is not in the Contents.`, with the file name in place of the ID for a page with no ID.\n   - A folder with no README: one finding on the page, line 1, `The folder has no README.md, so BR-F4-08 is in no Contents.`\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `documents`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `document(path: Path) -> Optional[SpecDocument]`.\n- `SpecDocument(path: Path, relative: str, text: str)` of `hscaffold.module.spec.check.document.document`: `path`, `relative`, `lines`, `masked`, `title_line`, `README = \"README.md\"`, `CONTENTS = \"## Contents\"`, `title() -> Optional[str]`, `sections() -> List[Tuple[int, str, str]]`, `links() -> List[Tuple[int, str]]` (line, target; code ignored), `anchors() -> Set[str]` (GitHub's anchors and HTML ids), `breadcrumb() -> Optional[str]`, `footer() -> Optional[str]`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "done_when": "`uv run pytest tests/module/spec/check/structure/test_link.py tests/module/spec/check/structure/test_navigation.py -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on both files pass.",
    "interface": "Both classes subclass `StructuralCheck` of `hscaffold.module.spec.check.base`, with `__init__(self, logger: Optional[Logger] = None) -> None` and `check(self, tree: SpecTree) -> List[SpecFinding]`.\n\n1. `src/hscaffold/module/spec/check/structure/link.py`\n   `class SpecLinkCheck(StructuralCheck)`: `NAME = SpecCheckName.LINKS`.\n   - Judges the links of every document of `tree.documents`, READMEs included, at the line of the link.\n   - A target with a scheme (`https:`, `mailto:`), or starting with `/`, is left alone. Nothing is ever fetched.\n   - The path is percent-decoded and resolved from the folder of the document. Any file or folder that exists is accepted, inside the specifications folder or not. Otherwise: `<target as written> does not exist.`\n   - An anchor is judged on the page itself (`#x`) and on a `.md` file. It is percent-decoded, loses U+FE0F and must be in `SpecDocument.anchors()`. A `.md` file outside the tree is read once as a `SpecDocument`, and one that cannot be read counts as having no anchor. Otherwise: `The anchor #x of <path as written> does not exist.`, or `The anchor #x does not exist.` on the page itself.\n\n2. `src/hscaffold/module/spec/check/structure/navigation.py`\n   `class SpecNavigationCheck(StructuralCheck)`: `NAME = SpecCheckName.NAVIGATION`.\n   - For each page of `tree.pages()`, never for a README:\n     - line 1: `No breadcrumb. Start the page with the links from the home page down to its folder.`\n     - line 1: `No title. Write one \"# \" heading.`\n     - `title_line`: `No status line. Write \"**Status:**\" below the title.` when no line outside code starts with `**Status:**`;\n     - last line of the file: `No footer. End the page with a rule and a line that holds the up link.`\n   - For each page, the README of its folder must link it from its `## Contents` section. Otherwise one finding per page on that README, at the line of `## Contents`, or 1 when it has none: `BR-F4-08 is not in the Contents.`, with the file name in place of the ID for a page with no ID.\n   - A folder with no README: one finding on the page, line 1, `The folder has no README.md, so BR-F4-08 is in no Contents.`\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `documents`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `id_of(document) -> Optional[str]`, `document(path: Path) -> Optional[SpecDocument]`.\n- `SpecDocument(path: Path, relative: str, text: str)` of `hscaffold.module.spec.check.document.document`: `path`, `relative`, `lines`, `masked`, `title_line`, `README = \"README.md\"`, `CONTENTS = \"## Contents\"`, `title() -> Optional[str]`, `sections() -> List[Tuple[int, str, str]]`, `links() -> List[Tuple[int, str]]` (line, target; code ignored), `anchors() -> Set[str]` (GitHub's anchors and HTML ids), `breadcrumb() -> Optional[str]`, `footer() -> Optional[str]`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "The specification check report",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/spec/check/report/__init__.py",
      "src/hscaffold/module/spec/check/report/report.py"
    ],
    "brief": "Write `SpecCheckReport`, exactly on the pinned interface, until its tests pass.\n\nSpecifications applied:\n- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: mock-up, states, plain output and accessibility. The questions, `--summary` and `--format json` are not part of this ticket.\n- REQ-T09-07, `docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md`: icons and colours come from the theme.\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`.\n\nEverything goes through `TerminalConsole`, never `print`. Use `write` for a line whose columns must be kept, and `text` with a role for a coloured line. The report sorts nothing: it groups neighbouring findings of one page. Log the counts at `INFO`.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/spec/check/report/report.py`\n`class SpecCheckReport`: `__init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None`.\n- `ORDER: ClassVar[Tuple[SpecCheckName, ...]]`: sections, ids, links, navigation, flowcharts.\n- `WIDTH_COLS_MIN: ClassVar[int] = 80`.\n- `write_report(self, folder: str, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None`. The findings come sorted and are printed in that order.\n\nPlain mode (`console.probe.is_plain()`):\n- no finding: nothing is written;\n- each finding on one line: `FAIL  <page>  line <line>  <check>  <message>`;\n- when `console.probe.width()` is known and under `WIDTH_COLS_MIN`: `FAIL  <page>`, then the finding line below.\n\nFinding line, in both modes: `f\"  line {line:<5}{check:<12}{message}\"`.\n\nRich mode:\n- header: `📚 Checking <folder>  <page_count> pages, <kind_count> kinds`, with the icon `console.theme.command_icon(\"spec\")`;\n- for each page with a breach, once: `❌ FAIL  <page>`, in the role `ThemeRole.ERROR`, then its finding lines;\n- with findings: `Checks   sections 1   ids 1   links 1   navigation 1   flowcharts 1` in `ORDER`, zeros included, then `❌ Result   FAIL: 5 breaches in 3 pages. Exit code 1.` (`1 breach in 1 page` in the singular);\n- with none: `✅ Result   ok: 214 pages, no breach. Exit code 0.`, in the role `ThemeRole.SUCCESS`.\n\nUsed:\n- `TerminalConsole(probe: Optional[ModeProbe] = None)` of `hscaffold.terminal.console.console`: `write(text: str) -> None` (no wrapping), `text(text: str, role: Optional[ThemeRole] = None) -> None` (wraps and collapses spaces), `probe`, `theme`.\n- `ModeProbe(environment, stdout, stdin)` of `hscaffold.terminal.mode.mode`: `is_plain() -> bool`, `width() -> Optional[int]`.\n- `LineKind`, `ThemeRole` of `hscaffold.terminal.theme.enums`; `console.theme.icon(LineKind.FAILED)` is `❌` and `icon(LineKind.DONE)` is `✅`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "done_when": "`uv run pytest tests/module/spec/check/report -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on `src/hscaffold/module/spec/check/report` pass.",
    "interface": "`src/hscaffold/module/spec/check/report/report.py`\n`class SpecCheckReport`: `__init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None`.\n- `ORDER: ClassVar[Tuple[SpecCheckName, ...]]`: sections, ids, links, navigation, flowcharts.\n- `WIDTH_COLS_MIN: ClassVar[int] = 80`.\n- `write_report(self, folder: str, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None`. The findings come sorted and are printed in that order.\n\nPlain mode (`console.probe.is_plain()`):\n- no finding: nothing is written;\n- each finding on one line: `FAIL  <page>  line <line>  <check>  <message>`;\n- when `console.probe.width()` is known and under `WIDTH_COLS_MIN`: `FAIL  <page>`, then the finding line below.\n\nFinding line, in both modes: `f\"  line {line:<5}{check:<12}{message}\"`.\n\nRich mode:\n- header: `📚 Checking <folder>  <page_count> pages, <kind_count> kinds`, with the icon `console.theme.command_icon(\"spec\")`;\n- for each page with a breach, once: `❌ FAIL  <page>`, in the role `ThemeRole.ERROR`, then its finding lines;\n- with findings: `Checks   sections 1   ids 1   links 1   navigation 1   flowcharts 1` in `ORDER`, zeros included, then `❌ Result   FAIL: 5 breaches in 3 pages. Exit code 1.` (`1 breach in 1 page` in the singular);\n- with none: `✅ Result   ok: 214 pages, no breach. Exit code 0.`, in the role `ThemeRole.SUCCESS`.\n\nUsed:\n- `TerminalConsole(probe: Optional[ModeProbe] = None)` of `hscaffold.terminal.console.console`: `write(text: str) -> None` (no wrapping), `text(text: str, role: Optional[ThemeRole] = None) -> None` (wraps and collapses spaces), `probe`, `theme`.\n- `ModeProbe(environment, stdout, stdin)` of `hscaffold.terminal.mode.mode`: `is_plain() -> bool`, `width() -> Optional[int]`.\n- `LineKind`, `ThemeRole` of `hscaffold.terminal.theme.enums`; `console.theme.icon(LineKind.FAILED)` is `❌` and `icon(LineKind.DONE)` is `✅`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`, `SpecCheckName` of `hscaffold.model.spec.check.enums`.",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "The check flow behind hscaffold spec check",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K10",
      "K11",
      "K13",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/spec/check/check.py"
    ],
    "brief": "Write `SpecCheck`, the flow that reads the tree, runs the five checks and prints the report, exactly on the pinned interface, until its tests pass.\n\nSpecifications applied:\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`: main flow steps 1 to 7 and 9, error flow 2c. Step 8, the semantic checks, belongs to T3.32 and later.\n- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`: exit codes, the Loading state.\n- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`, Configurable: the project's template gives the sections.\n- BR-F4-06, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md`.\n- NFR-PERF-03, `docs/specs/05-non-functional/performance.md`.\n\nHow: the sections of each kind of `tree.kinds` whose template is one of `SpecTemplateSet().entries()` are `TemplateSectionCheck().sections(PageTemplateSource(self.root, self.folder).text(kind, config))`. A kind with no such template stays out of the mapping, so that its pages are reported as having none. On a rich console only, `ProgressTracker(self.console, 1)` shows the reading: `begin_step(f\"Checking {self.folder}\", <number of files>, \"pages\")`, one `advance()` per file, `end_step()`, ended as failed if a page cannot be read. In plain mode it is not used, since it would print lines. The page count of the report is `len(tree.pages())` and the kind count is the number of kinds those pages have.\n\nIf a check itself is wrong, its file belongs to another task: report it in `blocked_by`.\n\nInterface (the tests and the code meet on it): 1. `src/hscaffold/module/spec/flow.py`\n   `class SpecFlow(LifecycleFlow)`, the base of `SpecFolder`, `SpecPageCreation` and `SpecCheck`.\n   - `DEFAULT_FOLDER: ClassVar[str] = \"docs/specs\"`, `MODULE_KEY: ClassVar[str] = \"modules.specs\"`.\n   - `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. Calls `super().__init__(roots, AiToolScope.PROJECT, console)`. Attributes `root: Path` (the project root) and `folder: str`.\n   - `_normalised_folder(self, folder: str) -> str`: `/` separators and no trailing `/`. Raises `SESpecFolderInvalid` (exit code 2) when it is empty, absolute or has a `.` or `..` segment.\n   - `_spec_config(self) -> HarnessConfig`: raises `SELifecycleConfigRefused` when `harness.yaml` cannot be used, and `SESpecModuleOff` (exit code 1) when `modules.specs` is false.\n\n2. `src/hscaffold/module/spec/check/check.py`\n   `class SpecCheck(SpecFlow)`: `COMMAND: ClassVar[str] = \"spec check\"`, `FOLDER_KEY: ClassVar[str] = \"specs.folder\"`; `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`.\n   - `read(self) -> SpecTree`: normalises the folder and reads every page, with a progress line on a rich terminal only. Raises `SESpecFolderInvalid`, `SESpecFolderMissing` (exit code 2, cause `Cannot check: docs/specs does not exist, the folder of specs.folder.`, action `Run hscaffold spec init, or name another folder with --folder.`) and `SESpecPageUnreadable` (exit code 2).\n   - `findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]`: the findings of the five checks, sorted by page, line, check in report order (sections, ids, links, navigation, flowcharts) and message. The sections asked for are those of the project's template: its override under `.hscaffold/overrides/`, else the shipped one.\n   - `check(self) -> ExitCode`: reads the configuration, then the tree, prints the report, and returns `ExitCode.SUCCESS` with no finding and `ExitCode.FAILURE` with one or more. It writes no file.\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `kinds`, `documents`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `kind_of(document) -> Optional[SpecKind]`.\n- The checks of `hscaffold.module.spec.check.structure`, each with `check(tree: SpecTree) -> List[SpecFinding]`: `section.SpecSectionCheck(templates: Dict[str, List[str]])`, `id.SpecIdCheck()`, `link.SpecLinkCheck()`, `navigation.SpecNavigationCheck()`, `flowchart.SpecFlowchartCheck()`.\n- `SpecCheckReport(console: TerminalConsole)` of `hscaffold.module.spec.check.report.report`: `ORDER: ClassVar[Tuple[SpecCheckName, ...]]`, `write_report(folder: str, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`.\n- `PageTemplateSource(root: Path, folder: str).text(kind: SpecKind, config: HarnessConfig) -> str` of `hscaffold.module.spec.page.template`, `TemplateSectionCheck().sections(text: str) -> List[str]` of `hscaffold.module.spec.template.section.check`, `SpecTemplateSet().entries() -> List[SpecTemplate]` of `hscaffold.module.spec.template.set`, `ProgressTracker` of `hscaffold.terminal.progress.progress`.",
    "done_when": "`uv run pytest tests/module/spec -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec` and `uv run mypy src/hscaffold/module/spec` pass.",
    "interface": "1. `src/hscaffold/module/spec/flow.py`\n   `class SpecFlow(LifecycleFlow)`, the base of `SpecFolder`, `SpecPageCreation` and `SpecCheck`.\n   - `DEFAULT_FOLDER: ClassVar[str] = \"docs/specs\"`, `MODULE_KEY: ClassVar[str] = \"modules.specs\"`.\n   - `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. Calls `super().__init__(roots, AiToolScope.PROJECT, console)`. Attributes `root: Path` (the project root) and `folder: str`.\n   - `_normalised_folder(self, folder: str) -> str`: `/` separators and no trailing `/`. Raises `SESpecFolderInvalid` (exit code 2) when it is empty, absolute or has a `.` or `..` segment.\n   - `_spec_config(self) -> HarnessConfig`: raises `SELifecycleConfigRefused` when `harness.yaml` cannot be used, and `SESpecModuleOff` (exit code 1) when `modules.specs` is false.\n\n2. `src/hscaffold/module/spec/check/check.py`\n   `class SpecCheck(SpecFlow)`: `COMMAND: ClassVar[str] = \"spec check\"`, `FOLDER_KEY: ClassVar[str] = \"specs.folder\"`; `__init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`.\n   - `read(self) -> SpecTree`: normalises the folder and reads every page, with a progress line on a rich terminal only. Raises `SESpecFolderInvalid`, `SESpecFolderMissing` (exit code 2, cause `Cannot check: docs/specs does not exist, the folder of specs.folder.`, action `Run hscaffold spec init, or name another folder with --folder.`) and `SESpecPageUnreadable` (exit code 2).\n   - `findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]`: the findings of the five checks, sorted by page, line, check in report order (sections, ids, links, navigation, flowcharts) and message. The sections asked for are those of the project's template: its override under `.hscaffold/overrides/`, else the shipped one.\n   - `check(self) -> ExitCode`: reads the configuration, then the tree, prints the report, and returns `ExitCode.SUCCESS` with no finding and `ExitCode.FAILURE` with one or more. It writes no file.\n\nUsed:\n- `SpecTree(folder: Path, kinds: Optional[List[SpecKind]] = None)` of `hscaffold.module.spec.check.tree.tree`: `kinds`, `documents`, `paths() -> List[Path]`, `add(path: Path) -> SpecDocument`, `pages() -> List[SpecDocument]`, `kind_of(document) -> Optional[SpecKind]`.\n- The checks of `hscaffold.module.spec.check.structure`, each with `check(tree: SpecTree) -> List[SpecFinding]`: `section.SpecSectionCheck(templates: Dict[str, List[str]])`, `id.SpecIdCheck()`, `link.SpecLinkCheck()`, `navigation.SpecNavigationCheck()`, `flowchart.SpecFlowchartCheck()`.\n- `SpecCheckReport(console: TerminalConsole)` of `hscaffold.module.spec.check.report.report`: `ORDER: ClassVar[Tuple[SpecCheckName, ...]]`, `write_report(folder: str, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None`.\n- `SpecFinding(page: str, line: int, check: SpecCheckName, message: str)` of `hscaffold.model.spec.check.finding.finding`.\n- `PageTemplateSource(root: Path, folder: str).text(kind: SpecKind, config: HarnessConfig) -> str` of `hscaffold.module.spec.page.template`, `TemplateSectionCheck().sections(text: str) -> List[str]` of `hscaffold.module.spec.template.section.check`, `SpecTemplateSet().entries() -> List[SpecTemplate]` of `hscaffold.module.spec.template.set`, `ProgressTracker` of `hscaffold.terminal.progress.progress`.",
    "wave": 5
  },
  {
    "id": "K18",
    "title": "The command class of hscaffold spec check, registered in the spec group",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K17"
    ],
    "files": [
      "src/hscaffold/command/spec/check.py",
      "src/hscaffold/command/spec/spec.py"
    ],
    "brief": "Write `SpecCheckCommand` and register it in the `spec` group, exactly on the pinned interface, until the tests pass.\n\nSpecifications applied:\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`: the command (Proposed name) and its exit codes.\n- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`.\n- The repository layout, `docs/specs/03-technical/repository-layout.md`: a command class holds no logic, so no branch, loop, `try`, `with` or comprehension.\n\nFollow `src/hscaffold/command/spec/new.py`, its docstring with usage and exit codes included: 0 with no breach, 1 with one or a module that is off, 2 when the check could not run (no `harness.yaml`, no folder, an invalid folder, an unreadable page). `--path`, `--changed`, `--base`, `--format` and `--summary` are Proposed and not delivered: do not add them.\n\nInterface (the tests and the code meet on it): 1. `src/hscaffold/command/spec/check.py`\n   `class SpecCheckCommand(LifecycleCommand)`, on `LifecycleCommand` of `hscaffold.command.lifecycle`.\n   - `NAME: ClassVar[str] = \"check\"`\n   - `HELP: ClassVar[str] = \"Check the specifications: sections, IDs, links, navigation and flowcharts.\"`\n   - `FOLDER_HELP: ClassVar[str] = \"Folder of the specifications, docs/specs when omitted.\"`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `callback(self) -> Callable[..., None]`: the bound `check` method.\n   - `check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecCheckCommand.FOLDER_HELP)] = None) -> None`: calls `SpecCheck(self._roots(), folder).check()` and leaves with its exit code through `self._leave(ctx, code)`.\n\n2. `src/hscaffold/command/spec/spec.py`\n   - `SpecCommand.add_to` also registers `SpecCheckCommand()` after `SpecNewCommand()`.\n   - `SpecCommand.HELP = \"Create and check the specifications folder and its pages.\"`\n\nUsed: `SpecCheck(roots: ScopeRoots, folder: Optional[str] = None)` of `hscaffold.module.spec.check.check`, with `check(self) -> ExitCode`. Plain output: nothing with no finding, else one line per finding, `FAIL  <page>  line <line>  <check>  <message>`. A missing folder raises `SESpecFolderMissing`, which prints `Cannot check: docs/specs does not exist, the folder of specs.folder.` and exits 2.",
    "done_when": "`uv run pytest tests/command -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold/command` pass, and `uv run hscaffold spec check --help` shows the help.",
    "interface": "1. `src/hscaffold/command/spec/check.py`\n   `class SpecCheckCommand(LifecycleCommand)`, on `LifecycleCommand` of `hscaffold.command.lifecycle`.\n   - `NAME: ClassVar[str] = \"check\"`\n   - `HELP: ClassVar[str] = \"Check the specifications: sections, IDs, links, navigation and flowcharts.\"`\n   - `FOLDER_HELP: ClassVar[str] = \"Folder of the specifications, docs/specs when omitted.\"`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `callback(self) -> Callable[..., None]`: the bound `check` method.\n   - `check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecCheckCommand.FOLDER_HELP)] = None) -> None`: calls `SpecCheck(self._roots(), folder).check()` and leaves with its exit code through `self._leave(ctx, code)`.\n\n2. `src/hscaffold/command/spec/spec.py`\n   - `SpecCommand.add_to` also registers `SpecCheckCommand()` after `SpecNewCommand()`.\n   - `SpecCommand.HELP = \"Create and check the specifications folder and its pages.\"`\n\nUsed: `SpecCheck(roots: ScopeRoots, folder: Optional[str] = None)` of `hscaffold.module.spec.check.check`, with `check(self) -> ExitCode`. Plain output: nothing with no finding, else one line per finding, `FAIL  <page>  line <line>  <check>  <message>`. A missing folder raises `SESpecFolderMissing`, which prints `Cannot check: docs/specs does not exist, the folder of specs.folder.` and exits 2.",
    "wave": 6
  },
  {
    "id": "K19",
    "title": "First run on this repository's own specifications, every finding listed",
    "agent": "implementer",
    "depends_on": [
      "K17"
    ],
    "files": [
      "tests/module/spec/check/repository/test_repository.py",
      "tests/module/spec/check/repository/known-findings.yaml"
    ],
    "brief": "Run the check for the first time on this repository's own `docs/specs/`, list every finding in `known-findings.yaml`, and write the test that fails on any finding not listed there. The list can only be made by running the finished check, so this task comes after the code, and both files are yours to write although they are under `tests/`.\n\nSpecifications applied:\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`, criterion 9, and criterion 9 of `docs/tickets/T3.07/TICKET.md`: every finding is fixed or listed. The pages of `docs/specs/` are read-only for agents, so every finding is listed and none is fixed here.\n- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`.\n\n1. This repository has no `harness.yaml`, so do not run the command. Load a minimal configuration, the text of `tests/module/spec/page/creation/helpers.py`, from a file in a temporary folder with `HarnessConfigFile`, then call `read()` and `findings(tree, config)` of a `SpecCheck` whose project root is the repository.\n2. Read the findings before you list them. **A finding that is wrong under the specifications is a fault of a check, never a line of the list**: report it in `blocked_by` with the file of that check and an example. Pages with no ID outside the kind folders (vision, roadmap, non-functional topics, the repository layout) are expected findings of BR-F4-01.\n3. Write `known-findings.yaml`: a mapping with the key `findings`, a list of `page`, `check` and `message`, sorted. Leave the line out, so that an edit elsewhere in a page does not break the test. Start the file with a comment that says what it is, that a line goes once its page is fixed, and that no line is added for a new page.\n4. `test_repository.py`, one `TestRepository` class: `test_every_finding_of_the_repository_is_listed` names each finding that is not listed, with its line, and `test_the_list_is_sorted_and_holds_no_double`. A listed finding that no longer exists does not fail, so that fixing a page never breaks the suite.\n\nIn your hand-off, give the number of findings per check and the pages concerned, for the review and the ticket's documents.\n\nInterface (the tests and the code meet on it): Used, already written:\n- `SpecCheck(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None)` of `hscaffold.module.spec.check.check`: `read(self) -> SpecTree`, `findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]`, sorted by page then line.\n- `SpecFinding` of `hscaffold.model.spec.check.finding.finding`: `page: str`, `line: int`, `check: SpecCheckName`, `message: str`.\n- `ScopeRoots(project: Path, home: Path)` of `hscaffold.model.lifecycle.root.roots`.\n- `HarnessConfigFile().load(path: Path) -> HarnessConfig` of `hscaffold.config.harness_config_file`.",
    "done_when": "`uv run pytest tests/module/spec/check/repository -n 2`, `uv run ruff check tests/module/spec/check/repository` and `uv run pytest tests/convention -n 2` pass, and removing one line of `known-findings.yaml` makes the first test fail and name that finding.",
    "interface": "Used, already written:\n- `SpecCheck(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None)` of `hscaffold.module.spec.check.check`: `read(self) -> SpecTree`, `findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]`, sorted by page then line.\n- `SpecFinding` of `hscaffold.model.spec.check.finding.finding`: `page: str`, `line: int`, `check: SpecCheckName`, `message: str`.\n- `ScopeRoots(project: Path, home: Path)` of `hscaffold.model.lifecycle.root.roots`.\n- `HarnessConfigFile().load(path: Path) -> HarnessConfig` of `hscaffold.config.harness_config_file`.",
    "wave": 6
  },
  {
    "id": "K20",
    "title": "READMEs of the spec module, the spec models and the command folder",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10",
      "K11",
      "K12",
      "K13",
      "K14",
      "K15",
      "K16",
      "K17",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/module/spec/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/module/spec/.graphify/graph.svg",
      "src/hscaffold/model/spec/README.md",
      "src/hscaffold/model/spec/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/model/spec/.graphify/graph.svg",
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/command/.graphify/graph.svg"
    ],
    "brief": "Update the three READMEs for the specification checks, then redraw their graphs (TKT-29, the `readme` skill). Read the code first and state only what it does.\n\nSpecifications applied:\n- UC-F4-03, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md`.\n- S-F4-01, `docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md`.\n- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`.\n- BR-F4-07, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md`.\n\n`src/hscaffold/module/spec/README.md`:\n- the status note, which still names the checks as what comes next;\n- the rows of UC-F4-03 and S-F4-01 in the table of what it delivers;\n- how `spec check` works, with a Mermaid flowchart: configuration, tree, the five checks, report, exit code;\n- one table of the five checks with what each refuses, and what is left alone: code, remote links, `_templates/`, `ids.md`, and the breadcrumb and footer of a README;\n- `SpecFlow`, the base the three flows now share: correct the sentence that says `SpecFolder` is the one class and extends `LifecycleFlow`, and the mentions of `_load_config`;\n- the structure tree, the usage with exit codes 0, 1 and 2, and the list of known findings of this repository, with a link to `tests/module/spec/check/repository/known-findings.yaml`.\n\n`src/hscaffold/model/spec/README.md`: add `SpecFinding`, `SpecCheckName` and their exceptions.\n\n`src/hscaffold/command/README.md`: add `hscaffold spec check [--folder <path>]`, its output and its exit codes.\n\nRedraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`, then correct the edge counts the README quotes. Write plain British English with no em dash. The README of a container folder above these three is not yours.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
