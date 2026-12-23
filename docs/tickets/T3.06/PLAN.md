# 🎫 T3.06: Page creation with its next free ID

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F4-02](../../specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)
- [🗃️ E-F4-02](../../specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md)
- [📏 BR-F4-02](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)
- [🗃️ E-F4-01](../../specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md)
- [📏 BR-F4-01 One page per item, with its ID](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
- [📏 BR-F4-03 A page keeps its template's sections, in order, none blank](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)
- [📏 BR-F4-06 A project may override the templates](../../specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)
- [📜 D25 Specification templates adapted to a developer tool](../../specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T3.06 delivers `hscaffold spec new <kind> --owner <owner> --title "<title>" [--batch <file.json>] [--folder <path>]` (UC-F4-02). The command creates a specification page from its template, using the project's override if there is one, else the shipped one (BR-F4-06). The page gets the next free ID of its kind and owner, chosen under a lock and never reused (E-F4-02, BR-F4-02). The page also gets its breadcrumb, its footer, the next link from its previous page and its `⬜` row in the Contents of its folder README (E-F4-01). All of its files are written or none are, so a failed run takes no ID (REQ-T01-03).

The plan has 14 tasks. Wave 1 has six test-writer tasks:
- the models;
- the ID allocation;
- the kind catalogue, the file name and the batch file;
- the template, navigation, Contents and transaction classes;
- the creation flow, covering every acceptance criterion;
- the command.

Then come:
- the Pydantic models (`model/spec/{kind,id,page}/`, D37) and the new `SESpecError` exceptions;
- the classes of `module/spec/id/` (`IdAllocationLock`, `RetiredIdRecord`, `SpecIdAllocator`);
- the kind catalogue, file name and batch file of `module/spec/page/`;
- the template, navigation, Contents and transaction classes;
- the `SpecPageCreation` flow;
- the `SpecNewCommand`, which holds no logic and is registered in `SpecCommand`;
- the README updates of `module/spec`, `model/spec` and `command`.

No other ticket is open. No folder is at the limit, and no class stem clashes with another in its folder. `module/spec/page/` holds exactly 5 Python files, with the sub-folders `kind/` and `navigation/`.

## 🧐 Assumptions

- The command name `hscaffold spec new`, its options (`--owner`, `--title`, `--batch`), the list of kinds, `specs.folder` and exit code 2 are Proposed in UC-F4-02 and the roadmap row; this ticket takes them as written there, to be confirmed by the owner.
- How a deleted ID is remembered (the file system alone, or a record of retired IDs) is left to this ticket by UC-F4-02 and BR-F4-02; the Proposed option, a record kept beside the folder README, is taken.
- The lock timeout `specs.lock-timeout-s` is Proposed; the batch file (`--batch`) is in UC-F4-02 but not in the roadmap row, so it is taken as part of this ticket and flagged for the reviewer.
- The paths are those of the roadmap row (`src/hscaffold/module/spec/page/`, `module/spec/id/`, `command/spec/new.py`).
- Kinds of `spec new`: the nine kinds of UC-F4-02's Proposed list that have a template shipped by T3.05 (uc, fl, br, e, s, req, i, d, q). `nfr` is left out because no NFR template is shipped, and this repository's non-functional pages carry no ID. Personas (`U`) are not a kind of the command, as UC-F4-02 does not list them. Both points are flagged for the reviewer.
- `specs.folder`, `specs.templates` and `specs.lock-timeout-s` are Proposed keys that `HarnessConfig` does not have. Like `spec init` (T3.05), the command takes `--folder` with the default `docs/specs`. The override folder stays `.hscaffold/overrides/<folder>/_templates/<template id>.md`, as T3.05 uses it. The lock timeout is the ClassVar `IdAllocationLock.TIMEOUT_S = 10.0` seconds (Proposed). Adding a `specs` section to `harness.yaml` is left to a ticket that changes the configuration model.
- The memory of IDs that UC-F4-02 and BR-F4-02 leave to T3.06 takes the Proposed option: a record `ids.md` beside each folder README, listing every ID `spec new` gave. The next number is above every number in the file names, in that record and in the folder README. The record is written last, in the same all-or-none transaction, so a failed write takes no ID.
- The allocation lock is a file `.ids.lock` at the root of the specifications folder, created exclusively with `os.open(O_CREAT | O_EXCL)` so that it works on Windows, macOS and Linux. A lock left by a killed run is named by the timeout error and removed by the person. `spec init` sees that file as foreign only while it exists.
- Decisions and questions are created directly in `06-decisions/` and `07-questions/`, the layout of the T3.05 skeleton. Their numbers are read across the whole section, sub-folders included, and are unpadded (`D25`, `Q6`), as E-F4-02 states.
- Owner folders are found as `02-functional/f<NN>-*` and `03-technical/t<NN>-*`, with two-digit padding as in this repository's specifications. Kind folders are named as in this repository: use-cases, flows, business-rules, data, screens, requirements, interfaces. A missing kind folder is treated as an owner with no folder: exit 2, and no folder is created (BR-F4-01).
- The new page keeps the template unchanged below its title, including its introductory paragraph, but its status line becomes `⬜ to specify`. A `---` and the footer are added at the end.
- The previous page is the page of the same folder, kind and owner with the highest number below the new one. Its footer gains a `➡️` link to the new page, which replaces any `➡️` it already holds. A page with no footer stops the creation with nothing written.
- A folder README whose `## Contents` section has no table (as in the T3.05 skeleton READMEs) gets the table `| | ID | Page | Status |` added. A README with no `## Contents` heading, or with a malformed row, stops the creation and names the line.
- The `--batch` file is taken as part of this ticket, as UC-F4-02 describes it. The roadmap row does not list it, so this is flagged for the reviewer. The pages of a batch are created in file order under one lock, each in its own transaction: a failure stops the batch, and the pages already created stay.
- The option `--flow <folder>` of UC-F4-02 is left out, because no page states what it does. `--from-code` is out of scope (T3.08).
- The TICKET's summary writes `spec new <kind> <title>`, but its acceptance criteria and UC-F4-02 write `--title`. The UC-F4-02 form is taken.
- `spec new` needs `harness.yaml` with `modules.specs` true, like `spec init`, because UC-F4-02 step 2 reads the configuration.
- Following D37, the new Pydantic models (`SpecKind`, `SpecOwnerKind`, `SpecId`, `SpecPageRequest`) go in `src/hscaffold/model/spec/{kind,id,page}/`, with their tests in `tests/model/spec/`. These folders are beyond the ones TICKET.md lists. The kind catalogue goes in `src/hscaffold/module/spec/page/kind/kinds.yaml`, as data rather than code.
- Class names in each folder have distinct stems, to pass the `one-class-per-entity` scanner: `IdAllocationLock`, `RetiredIdRecord` and `SpecIdAllocator` in `id/`, and `PageFileName`, `PageTemplateSource`, `SpecWriteTransaction`, `PageBatchFile` and `SpecPageCreation` in `page/`. `page/` holds five Python files, which is the limit.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K08](#k08) | 2 of 2 |
| 3 | [K09](#k09), [K10](#k10), [K11](#k11) | 3 of 3 |
| 4 | [K12](#k12) | 1 of 1 |
| 5 | [K13](#k13) | 1 of 1 |
| 6 | [K14](#k14) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the specification kind, ID and page request models | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests of the ID lock, the record of given IDs and the allocator | 🧪 test-writer | none | [K08](#k08), [K09](#k09) |
| 1 | [K03](#k03) Tests of the kind catalogue, the page file name and the batch file | 🧪 test-writer | none | [K08](#k08), [K10](#k10) |
| 1 | [K04](#k04) Tests of the page template, the navigation, the Contents and the write transaction | 🧪 test-writer | none | [K08](#k08), [K11](#k11) |
| 1 | [K05](#k05) Tests of the page creation flow, one per acceptance criterion | 🧪 test-writer | none | [K08](#k08), [K12](#k12) |
| 1 | [K06](#k06) Tests of the hscaffold spec new command | 🧪 test-writer | none | [K13](#k13) |
| 2 | [K07](#k07) Pydantic models of the specification kind, ID and page request | 🐍 implementer | [K01](#k01) | [K09](#k09), [K10](#k10), [K11](#k11), [K14](#k14) |
| 2 | [K08](#k08) Errors of page creation in the SESpecError family | 🐍 implementer | [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | [K09](#k09), [K10](#k10), [K11](#k11), [K14](#k14) |
| 3 | [K09](#k09) ID allocation: lock, record of given IDs and allocator | 🐍 implementer | [K02](#k02), [K07](#k07), [K08](#k08) | [K12](#k12), [K14](#k14) |
| 3 | [K10](#k10) Kind catalogue, page file name and batch file | 🐍 implementer | [K03](#k03), [K07](#k07), [K08](#k08) | [K12](#k12), [K14](#k14) |
| 3 | [K11](#k11) Page template source, navigation, Contents and the write transaction | 🐍 implementer | [K04](#k04), [K07](#k07), [K08](#k08) | [K12](#k12), [K14](#k14) |
| 4 | [K12](#k12) The page creation flow behind hscaffold spec new | 🐍 implementer | [K05](#k05), [K09](#k09), [K10](#k10), [K11](#k11) | [K13](#k13), [K14](#k14) |
| 5 | [K13](#k13) The command class of hscaffold spec new, registered in the spec group | 🐍 implementer | [K06](#k06), [K12](#k12) | [K14](#k14) |
| 6 | [K14](#k14) READMEs of the spec module, the spec models and the command folder | 📝 doc-writer | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the specification kind, ID and page request models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the ID lock, the record of given IDs and the allocator"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the kind catalogue, the page file name and the batch file"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the page template, the navigation, the Contents and the write transaction"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the page creation flow, one per acceptance criterion"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the hscaffold spec new command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Pydantic models of the specification kind, ID and page request"]:::implementer
    K08["K08 · 🐍 implementer<br/>Errors of page creation in the SESpecError family"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>ID allocation: lock, record of given IDs and allocator"]:::implementer
    K10["K10 · 🐍 implementer<br/>Kind catalogue, page file name and batch file"]:::implementer
    K11["K11 · 🐍 implementer<br/>Page template source, navigation, Contents and the write transaction"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>The page creation flow behind hscaffold spec new"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The command class of hscaffold spec new, registered in the spec group"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K14["K14 · 📝 doc-writer<br/>READMEs of the spec module, the spec models and the command folder"]:::doc_writer
  end
  K01 --> K07
  K02 --> K08
  K03 --> K08
  K04 --> K08
  K05 --> K08
  K02 --> K09
  K07 --> K09
  K08 --> K09
  K03 --> K10
  K07 --> K10
  K08 --> K10
  K04 --> K11
  K07 --> K11
  K08 --> K11
  K05 --> K12
  K09 --> K12
  K10 --> K12
  K11 --> K12
  K06 --> K13
  K12 --> K13
  K07 --> K14
  K08 --> K14
  K09 --> K14
  K10 --> K14
  K11 --> K14
  K12 --> K14
  K13 --> K14
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the specification kind, ID and page request models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/model/spec/kind/test_kind.py`
- `tests/model/spec/kind/test_enums.py`
- `tests/model/spec/id/test_id.py`
- `tests/model/spec/page/test_request.py`

**Done when:** The four files exist and `uv run ruff check tests/model/spec` passes. `uv run pytest tests/model/spec -n 2` fails only because `hscaffold.model.spec.kind`, `hscaffold.model.spec.id` and `hscaffold.model.spec.page` do not exist yet.

**Brief:**

Write the tests, before the code, of the three new Pydantic models of ticket T3.06 and of the enum `SpecOwnerKind`, exactly on the interface pinned below.

Specifications applied:
- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`. The ID text: kind, owner and number joined with dashes. The number has at least two digits, but decisions and questions are `D<n>` and `Q<n>`, unpadded.
- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`.
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`. Its batch objects (kind, owner, title) become `SpecPageRequest`.
- D25, `docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md`: one kind per template.
- The repository layout, `docs/specs/03-technical/repository-layout.md`, and D37: models in `model/`.

AGENT.md, "Tests":
- one `Test<Model>` class per file, with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`;
- `test_enums.py` with one `TestEnums` class;
- no `__init__.py` in `tests/` and no `unittest.mock`;
- assert the specific exception, such as `pytest.raises(SESpecIdInvalidNumber)`;
- use `pytest.mark.parametrize` for the cases of one behaviour.

What to cover:
- `SpecId.text` gives `BR-F4-08` for `(BR, F4, 8)`, `D25` for `(D, None, 25, digits=1)` and `REQ-T01-03` for `(REQ, T01, 3)`. `slug` is the lower-cased text.
- `SpecId` refuses a `bool` number, 0, a negative number, a lower-case prefix, an owner `F04` or `X1`, and digits out of `[1, 4]`.
- The cross-field rule of `SpecKind` on owner and folder.
- `SpecPageRequest` lower-cases the kind, upper-cases the owner, turns an empty owner into `None`, and refuses an empty title or one of several lines.
- Round trip through `model_dump(by_alias=True)` and `model_validate`.

Interface (the tests and the code meet on it): Package `hscaffold.model.spec`, with an `__init__.py` in each new folder.

Rules for every model (D37, AGENT.md "Pydantic models"):
- `model` imports only `hscaffold.model` and `hscaffold.exception`, and never logs.
- No `@classmethod`.
- Validators are named `validate_<field>`, use `mode="before"`, and raise the field's own exception with `(cause: str, action: str)`.
- Every model has `ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)`.
- Strings are stripped and an empty one is refused. `None` becomes the default where there is one. A `bool` is refused where an `int` is expected.

1. `src/hscaffold/model/spec/kind/enums.py`
   - `@unique class SpecOwnerKind(StrEnum)`: `FUNCTIONAL = "functional"`, `NONE = "none"`, `TECHNICAL = "technical"`.

2. `src/hscaffold/model/spec/kind/kind.py`
   - `class SpecKind(BaseModel)`: one kind of page of the catalogue `kinds.yaml`.
   - ClassVars:
     - `CODE_PATTERN = r"^[a-z]+$"`
     - `PREFIX_PATTERN = r"^[A-Z]+$"`
     - `TEMPLATE_PATTERN = r"^[a-z0-9]+(-[a-z0-9]+)*$"`
     - `DIGITS_MIN = 1`
     - `DIGITS_MAX = 4`
   - Fields:
     - `code: str`, such as `"br"`
     - `prefix: str`, such as `"BR"`
     - `template: str`: the template id of `templates.yaml`, such as `"business-rule"`
     - `icon: str`: non-empty, such as `"📏"`
     - `section: str`: a relative path below the specifications folder, with `/` separators, such as `"02-functional"`. It holds no `\`, starts with no `/`, has no drive letter and no empty, `.` or `..` segment.
     - `folder: Optional[str] = None`: one folder name matching `TEMPLATE_PATTERN` below the owner folder, such as `"business-rules"`. `None` when the pages sit in the section folder.
     - `owner: SpecOwnerKind`
     - `digits: int = 2`: the minimum width of the number, in `[DIGITS_MIN, DIGITS_MAX]`.
   - `@model_validator(mode="after")`: an owner `FUNCTIONAL` or `TECHNICAL` needs a folder, and `NONE` needs `folder` to be `None`. Otherwise it raises `SESpecKindInvalidFolder`.
   - Exceptions, in `src/hscaffold/model/spec/kind/exception/spec_kind_exceptions.py`, re-exported by `exception/__init__.py` in a sorted `__all__`:
     - `SEInvalidSpecKindException(SEInvalidModelException)` first;
     - then, each a subclass of it: `SESpecKindInvalidCode`, `SESpecKindInvalidDigits`, `SESpecKindInvalidFolder`, `SESpecKindInvalidIcon`, `SESpecKindInvalidOwner`, `SESpecKindInvalidPrefix`, `SESpecKindInvalidSection`, `SESpecKindInvalidTemplate`.

3. `src/hscaffold/model/spec/id/id.py`
   - `class SpecId(BaseModel)`: one specification ID (E-F4-02).
   - ClassVars:
     - `PREFIX_PATTERN = r"^[A-Z]+$"`
     - `OWNER_PATTERN = r"^(F[1-9][0-9]*|T[0-9]{2})$"`
     - `NUMBER_MIN = 1`
     - `DIGITS_MIN = 1`
     - `DIGITS_MAX = 4`
   - Fields: `prefix: str`, `owner: Optional[str] = None`, `number: int` (at least `NUMBER_MIN`, `bool` refused), `digits: int = 2` (in `[DIGITS_MIN, DIGITS_MAX]`).
   - Properties, under the public banner:
     - `text -> str`: the prefix, the owner when there is one, and the number zero-padded to `digits`, joined with `-`. `SpecId(prefix="BR", owner="F4", number=8).text == "BR-F4-08"`, `SpecId(prefix="D", number=25, digits=1).text == "D25"`, `SpecId(prefix="REQ", owner="T01", number=3).text == "REQ-T01-03"`.
     - `slug -> str`: `text` lower-cased, such as `"br-f4-08"` or `"d25"`.
   - Exceptions, in `src/hscaffold/model/spec/id/exception/spec_id_exceptions.py`, re-exported in a sorted `__all__`: `SEInvalidSpecIdException(SEInvalidModelException)` first, then `SESpecIdInvalidDigits`, `SESpecIdInvalidNumber`, `SESpecIdInvalidOwner`, `SESpecIdInvalidPrefix`.

4. `src/hscaffold/model/spec/page/request.py`
   - `class SpecPageRequest(BaseModel)`: one page to create, from the command line or one object of a batch file.
   - Fields:
     - `kind: str`: stripped, lower-cased, non-empty.
     - `owner: Optional[str] = None`: stripped and upper-cased. An empty string becomes `None`.
     - `title: str`: stripped, non-empty, one line. A value holding `\n` or `\r` is refused.
   - Exceptions, in `src/hscaffold/model/spec/page/exception/spec_page_request_exceptions.py`, re-exported in a sorted `__all__`: `SEInvalidSpecPageRequestException(SEInvalidModelException)` first, then `SESpecPageRequestInvalidKind`, `SESpecPageRequestInvalidOwner`, `SESpecPageRequestInvalidTitle`.

### <a id="k02"></a>K02: Tests of the ID lock, the record of given IDs and the allocator

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/id/test_lock.py`
- `tests/module/spec/id/test_record.py`
- `tests/module/spec/id/test_allocator.py`

**Done when:** The three files exist and `uv run ruff check tests/module/spec/id` passes. `uv run pytest tests/module/spec/id -n 2` fails only because `hscaffold.module.spec.id` and the new exceptions do not exist yet.

**Brief:**

Write the tests, before the code, of the ID allocation of ticket T3.06, in `src/hscaffold/module/spec/id/`, on the interface pinned below.

Specifications applied:
- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`: the highest number of the kind and owner plus one, never reallocated.
- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`.
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: main flow steps 3 and 4, alternative flow 4a, error flow 3a, and the non-functional notes on the lock.
- The reliability budget, `docs/specs/05-non-functional/reliability-and-repeatability.md`: safe when several agents run at once.

Work in `tmp_path`. Build `SpecKind` values directly, for example `SpecKind(code="br", prefix="BR", template="business-rule", icon="📏", section="02-functional", folder="business-rules", owner=SpecOwnerKind.FUNCTIONAL)`, or a decision kind `(d, D, decision, 📜, 06-decisions, None, NONE, digits=1)`.

Cover:
- Lock:
  - acquire creates `.ids.lock` holding the holder text;
  - a second lock with `timeout_s=0.2` raises `SESpecIdLockTimeout`, whose cause names the holder;
  - release removes the file, and releasing twice is safe;
  - release by a lock that does not hold it leaves the file;
  - two threads that each acquire, append to a list and release never overlap.
- Record:
  - a missing file reads `[]`;
  - `render` adds the header and `- BR-F4-08`, and writes nothing;
  - the IDs read back in file order;
  - a file that is not UTF-8 raises `SESpecIdRecordUnreadable`.
- Allocator `parse`:
  - `BR-F4-07` gives number 7;
  - `br-f4-07-x.md` gives 7;
  - `BR-F5-07` and `UC-F4-07` give `None` for kind br, owner F4;
  - `d25-x.md` gives `D25`.
- Allocator `next_id`:
  - pages 01 to 07 give `BR-F4-08`;
  - page 03 deleted still gives `BR-F4-08`;
  - 09 in the record, with no page 09 on disk, gives 10;
  - an ID written only in `README.md` counts;
  - pages of another owner are ignored;
  - a decision in a sub-folder (`06-decisions/product/d25-x.md`) counts for kind d;
  - an empty folder gives `BR-F4-01`;
  - `next_id` writes no file.

Tests follow AGENT.md "Tests": one `Test<Subject>` class per file, no `__init__.py` and no mocks.

Interface (the tests and the code meet on it): Package `hscaffold.module.spec.id`, in `src/hscaffold/module/spec/id/__init__.py`.

Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.

Built on:
- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder: Optional[str]`, `owner: SpecOwnerKind` and `digits: int = 2`.
- `hscaffold.model.spec.kind.enums.SpecOwnerKind`: `FUNCTIONAL`, `NONE`, `TECHNICAL`.
- `hscaffold.model.spec.id.id.SpecId`, with the fields `prefix: str`, `owner: Optional[str] = None`, `number: int` and `digits: int = 2`, and the properties `text` (`"BR-F4-08"`, `"D25"`) and `slug` (`"br-f4-08"`).

1. `src/hscaffold/module/spec/id/lock.py`
   - `class IdAllocationLock`: the lock of the ID allocation of one specifications folder. It is a file created exclusively (`os.open` with `O_CREAT | O_EXCL | O_WRONLY`), safe across processes and threads.
   - ClassVars: `FILE_NAME = ".ids.lock"`, `TIMEOUT_S = 10.0`, `POLL_INTERVAL_S = 0.05`.
   - `__init__(self, folder: Path, timeout_s: Optional[float] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None) -> None`. Attributes: `folder`, `path` (`folder / FILE_NAME`), `timeout_s` (defaults to `TIMEOUT_S`), `poll_interval_s` (defaults to `POLL_INTERVAL_S`), and `held: bool` (`False` until acquired).
   - `holder(self) -> Optional[str]`: the text of the lock file, `"pid <pid> on <host> since <UTC ISO time>"`, or `None` when the lock is free.
   - `acquire(self) -> None`: create the lock file with the holder text, retrying every `poll_interval_s` up to `timeout_s`. Raises `SESpecIdLockTimeout`, whose cause names the holder, when the lock is still held.
   - `release(self) -> None`: remove the lock file when this instance holds it. Otherwise it does nothing. It is safe to call twice.

2. `src/hscaffold/module/spec/id/record.py`
   - `class RetiredIdRecord`: the record of every ID that `spec new` gave in a folder, kept beside the folder README, so that the ID of a deleted page is never reused (BR-F4-02).
   - ClassVars: `FILE_NAME = "ids.md"`, and `HEADER: str`, the text written above the list: a `# ` heading line, a blank line, one sentence saying the file is written by `hscaffold spec new` and must not be edited, and a blank line.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `read(self, folder: Path) -> List[str]`: the ID texts listed in `folder / FILE_NAME`, one line `- <ID>` each, in file order. `[]` when the file does not exist. Raises `SESpecIdRecordUnreadable` when the file cannot be read or is not UTF-8.
   - `render(self, folder: Path, spec_id: SpecId) -> str`: the text of the record with the line `- <spec_id.text>` appended, with `HEADER` first when the file does not exist yet. Writes nothing. Raises `SESpecIdRecordUnreadable`.

3. `src/hscaffold/module/spec/id/allocator.py`
   - `class SpecIdAllocator`: the next free ID of a kind and owner (E-F4-02, BR-F4-02).
   - `__init__(self, record: Optional[RetiredIdRecord] = None, logger: Optional[Logger] = None) -> None`. `record` defaults to a new `RetiredIdRecord()`.
   - `parse(self, text: str, kind: SpecKind, owner: Optional[str]) -> Optional[SpecId]`: the ID that starts `text`, read without regard to case, when it is of the kind and owner. `text` is an ID (`"BR-F4-07"`) or a file name (`"br-f4-07-x.md"`).
     - The number must be followed by the end of the text or by a character that is not a letter or a digit.
     - `"BR-F4-07"` for kind br and owner F5 gives `None`. `"D25"` and `"d25-x.md"` give `D25` for kind d with owner `None`.
     - The `SpecId` returned has `digits=kind.digits`. Returns `None` when nothing matches.
   - `next_id(self, kind: SpecKind, owner: Optional[str], folder: Path) -> SpecId`: the highest number of the kind and owner plus one, or 1 when there is none, read from:
     - (a) the file names directly in `folder`, and in every sub-folder when `kind.owner` is `SpecOwnerKind.NONE`;
     - (b) `RetiredIdRecord.read(folder)`;
     - (c) every ID of the kind and owner written in `folder / "README.md"`, when it exists.
     - It never returns a number those hold. It only reads, and takes no lock: the caller holds an `IdAllocationLock`. Raises `SESpecIdRecordUnreadable`.

Exceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family of `src/hscaffold/module/spec/exception/spec_errors.py`). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` ClassVar from `hscaffold.exception.enums.ExitCode`:
- `SESpecIdLockTimeout(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`: the ID lock is still held after the timeout. The cause names the holder.
- `SESpecIdRecordUnreadable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`: the record `ids.md` cannot be read.

### <a id="k03"></a>K03: Tests of the kind catalogue, the page file name and the batch file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/page/kind/test_catalog.py`
- `tests/module/spec/page/test_name.py`
- `tests/module/spec/page/test_batch.py`

**Done when:** The three files exist and `uv run ruff check tests/module/spec/page` passes. `uv run pytest tests/module/spec/page/kind tests/module/spec/page/test_name.py tests/module/spec/page/test_batch.py -n 2` fails only because the modules and exceptions pinned do not exist yet.

**Brief:**

Write the tests, before the code, of the kind catalogue, the file name of a new page and the batch file of ticket T3.06, on the interface pinned below.

Specifications applied:
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: the kinds of the preconditions, main flow step 5 (`br-f4-08-copies-are-masked.md`), alternative flow 1a (batch), error flow 2b (unknown kind: list the kinds), and the non-functional notes (names valid on every system, at most 100 characters).
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.
- D25, `docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md`: one kind per template.
- The platforms budget, `docs/specs/05-non-functional/platforms.md`.

Cover:
- Catalogue:
  - the shipped `kinds.yaml` gives the nine kinds, in the order and with the values of the interface;
  - every `template` names an entry of `SpecTemplateSet().entries()`;
  - `find(" BR ")` gives br;
  - `find("nfr")` raises `SESpecKindUnknown`, whose cause lists `uc, fl, br, e, s, req, i, d, q`;
  - catalogues written to `tmp_path` that are missing, not YAML, without the `kinds` list, with a refused entry, or with a duplicate code or prefix raise `SESpecKindCatalogUnreadable`.
- Name:
  - the slugs of the examples;
  - accents are folded: `"Créer une page"` gives `"creer-une-page"`;
  - `file_name(BR-F4-08, "Copies are masked")` gives `"br-f4-08-copies-are-masked.md"`;
  - a 300-character title gives a name of at most 100 characters that ends in `.md` and has no trailing `-` before it;
  - a title of punctuation only raises `SESpecPageRequestInvalid`.
- Batch:
  - a list of three objects gives three requests in order;
  - a missing file, invalid JSON, an object instead of a list, an empty list, or an object with an unknown key or an empty title raises `SESpecPageRequestInvalid`.

Tests follow AGENT.md "Tests": one `Test<Subject>` class per file, no `__init__.py` and no mocks.

Interface (the tests and the code meet on it): Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.

Built on:
- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder: Optional[str] = None`, `owner: SpecOwnerKind` and `digits: int = 2`.
- `hscaffold.model.spec.kind.enums.SpecOwnerKind`: `FUNCTIONAL = "functional"`, `NONE = "none"`, `TECHNICAL = "technical"`.
- `hscaffold.model.spec.id.id.SpecId`, with the fields `prefix`, `owner: Optional[str] = None`, `number: int` and `digits: int = 2`, and the properties `text` (`"BR-F4-08"`) and `slug` (`"br-f4-08"`).
- `hscaffold.model.spec.page.request.SpecPageRequest`, with the fields `kind: str`, `owner: Optional[str] = None` and `title: str`. It raises the `SEInvalidSpecPageRequestException` family.
- `hscaffold.module.spec.template.set.SpecTemplateSet().entries()`.

1. `src/hscaffold/module/spec/page/kind/catalog.py`, with its data `src/hscaffold/module/spec/page/kind/kinds.yaml`
   - `class SpecKindCatalog`: the catalogue of the kinds of page, read from `kinds.yaml`.
   - ClassVars: `CATALOG_FILE = "kinds.yaml"`, `LIST_KEY = "kinds"`.
   - `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `folder` defaults to the folder of `catalog.py`.
   - `kinds(self) -> List[SpecKind]`: the entries in file order. Raises `SESpecKindCatalogUnreadable` when the file is missing, cannot be read, is not YAML, is not a mapping with a list under `kinds`, holds an entry `SpecKind` refuses, or holds two entries that share a code or a prefix.
   - `find(self, code: str) -> SpecKind`: the kind whose code is `code`, stripped and lower-cased. Raises `SESpecKindUnknown`, whose cause lists every code of the catalogue in file order, joined with `", "`: `uc, fl, br, e, s, req, i, d, q`. Also raises `SESpecKindCatalogUnreadable`.
   - `kinds.yaml` holds a list under `kinds`. Each entry has the keys `code`, `prefix`, `template`, `icon`, `section`, `folder`, `owner` and `digits`, in this order:

     | code | prefix | template | icon | section | folder | owner | digits |
     | --- | --- | --- | --- | --- | --- | --- | --- |
     | uc | UC | use-case | 📝 | 02-functional | use-cases | functional | 2 |
     | fl | FL | flow | 🔀 | 02-functional | flows | functional | 2 |
     | br | BR | business-rule | 📏 | 02-functional | business-rules | functional | 2 |
     | e | E | entity | 🗃️ | 02-functional | data | functional | 2 |
     | s | S | screen | 🖥️ | 02-functional | screens | functional | 2 |
     | req | REQ | requirement | 📌 | 03-technical | requirements | technical | 2 |
     | i | I | interface | 🔌 | 03-technical | interfaces | technical | 2 |
     | d | D | decision | 📜 | 06-decisions | null | none | 1 |
     | q | Q | question | ❓ | 07-questions | null | none | 1 |

2. `src/hscaffold/module/spec/page/name.py`
   - `class PageFileName`: the file name of a new page, valid on Windows, macOS and Linux.
   - ClassVars: `SUFFIX = ".md"`, `NAME_CHARS_MAX = 100`.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `slug(self, title: str) -> str`: the title folded to ASCII (`unicodedata` NFKD, with what is not ASCII dropped) and lower-cased. Every run of characters outside `[a-z0-9]` becomes one `-`, and `-` is stripped at both ends. `"Copies are masked"` gives `"copies-are-masked"`, and `"A page keeps its template's sections"` gives `"a-page-keeps-its-template-s-sections"`.
   - `file_name(self, spec_id: SpecId, title: str) -> str`: `"<spec_id.slug>-<slug(title)>.md"`. When it is longer than `NAME_CHARS_MAX` characters with its suffix, the slug is cut at its last `-` that keeps it within the limit (a hard cut when there is none). `SpecId BR-F4-08` with `"Copies are masked"` gives `"br-f4-08-copies-are-masked.md"`. Raises `SESpecPageRequestInvalid` when `slug(title)` is empty.

3. `src/hscaffold/module/spec/page/batch.py`
   - `class PageBatchFile`: the batch file of `--batch`, a JSON list with one object per page.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `read(self, path: Path) -> List[SpecPageRequest]`: the requests in file order. Each object `{"kind", "owner", "title"}` is validated by `SpecPageRequest.model_validate`. Raises `SESpecPageRequestInvalid` when the file is missing, cannot be read, is not UTF-8, is not JSON or is not a non-empty list, or when an object is refused. The cause then names the object's index.

Exceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` from `hscaffold.exception.enums.ExitCode`:
- `SESpecKindCatalogUnreadable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`.
- `SESpecKindUnknown(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`. The cause lists every known kind code.
- `SESpecPageRequestInvalid(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`.

### <a id="k04"></a>K04: Tests of the page template, the navigation, the Contents and the write transaction

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/page/test_template.py`
- `tests/module/spec/page/test_transaction.py`
- `tests/module/spec/page/navigation/test_link.py`
- `tests/module/spec/page/navigation/test_contents.py`

**Done when:** The four files exist and `uv run ruff check tests/module/spec/page` passes. `uv run pytest tests/module/spec/page/test_template.py tests/module/spec/page/test_transaction.py tests/module/spec/page/navigation -n 2` fails only because the modules and exceptions pinned do not exist yet.

**Brief:**

Write the tests, before the code, of how a new page's text, its navigation and its Contents row are built and written all or none (ticket T3.06), on the interface pinned below.

Specifications applied:
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: main flow steps 2, 6 and 7, error flows 6b and 7a, and the postconditions.
- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`: the breadcrumb, sections, footer, Contents row and status `⬜` to specify.
- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`.
- BR-F4-06, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md`.
- REQ-T01-03, `docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md`.

Formats to copy are in this repository: the breadcrumb and footer of any page of `docs/specs/02-functional/f04-specifications/business-rules/`, and the Contents table of its `README.md`.

Cover:
- Template:
  - `text` of the br kind holds the shipped business-rule sections in order;
  - an override file at `<tmp>/.hscaffold/overrides/docs/specs/_templates/business-rule.md` replaces it, as `tests/module/spec/folder/test_render.py` writes overrides;
  - a use-case override without `## Flowchart` raises `SESpecTemplateSectionRemoved`;
  - an override with no section raises `SESpecTemplateNoSection`;
  - `page` gives the breadcrumb first, then the heading and `**Status:** ⬜ to specify`, the template's `## ` sections in order, its own status line gone, then `---` and the footer last.
  - Build `HarnessConfig` from a valid `harness.yaml` mapping, as `tests/module/spec/folder/test_render.py` does.
- Link:
  - the breadcrumb of a tree with root, section, capability and kind READMEs gives `🏠 [..](../../../README.md) › ... › 📏 [Business rules](README.md) › 📏 BR-F4-08 X`;
  - a README with no heading raises `SESpecNavigationUnparsable` naming it;
  - `link` of a page;
  - `footer` with and without a previous page;
  - `linked` adds `➡️` to a footer that has none, and replaces an existing `➡️`;
  - a page with no footer raises `SESpecNavigationUnparsable`.
- Contents:
  - `ids` of the table;
  - `added` appends the row after the last row;
  - a section without a table gets the header, the rule and the row;
  - no `## Contents` raises `SESpecContentsUnparsable` naming line 1;
  - a row with three cells raises it naming that row's line.
- Transaction:
  - three files written, two new and one replaced;
  - when one target fails (its path is an existing directory), every file is back to its bytes, the new ones are absent, no temporary file is left, and `SESpecPageUnwritable` is raised;
  - a missing parent folder fails and creates no folder.

Tests follow AGENT.md "Tests": one `Test<Subject>` class per file, no `__init__.py` and no mocks.

Interface (the tests and the code meet on it): Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.

Built on:
- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder`, `owner` and `digits`.
- `hscaffold.model.spec.id.id.SpecId`, with the properties `text` and `slug`.
- `hscaffold.module.spec.template.set.SpecTemplateSet`, with `entries()` and `templates()`.
- `hscaffold.module.spec.template.section.check.TemplateSectionCheck`, with `check(template: SpecTemplate, text: str, source: str) -> None`.
- `hscaffold.managed.template.template.TemplateRenderer(templates)`, with `.render(template_id, config).text`.
- `hscaffold.managed.override.folder.OverrideFolder(root)`, with `.merge_all(rendered: Mapping[str, str]) -> OverrideReport` (fields `merged`, `applied`) and `DEFAULT_FOLDER = ".hscaffold/overrides"`.
- `hscaffold.model.config.harness.config.config.HarnessConfig`.

1. `src/hscaffold/module/spec/page/template.py`
   - `class PageTemplateSource`: the template of a kind (the project's override if there is one, else the shipped one, BR-F4-06), and the text of a new page built from it.
   - ClassVars: `TEMPLATES_FOLDER = "_templates"`, `STATUS_PREFIX = "**Status:**"`, `STATUS = "⬜ to specify"`.
   - `__init__(self, root: Path, folder: str, template_set: Optional[SpecTemplateSet] = None, section_check: Optional[TemplateSectionCheck] = None, logger: Optional[Logger] = None) -> None`. `root` is the project root. `folder` is the specifications folder relative to it, with `/` separators (`"docs/specs"`).
   - `text(self, kind: SpecKind, config: HarnessConfig) -> str`:
     - the shipped template whose id is `kind.template`, rendered with `TemplateRenderer(template_set.templates()).render(id, config).text`;
     - merged through `OverrideFolder(root).merge_all({f"{folder}/_templates/{id}.md": text})`, so that an override file at `.hscaffold/overrides/<folder>/_templates/<id>.md` replaces the shipped text;
     - an override that applies is checked with `section_check.check(entry, merged text, f".hscaffold/overrides/{folder}/_templates/{id}.md")`.
     - Raises `SESpecTemplateSetUnreadable` (also when no entry has the id), `SETemplateNotFound`, `SETemplateVariableMissing`, `SETemplateVariableInvalid`, `SESpecTemplateNoSection` and `SESpecTemplateSectionRemoved`.
   - `page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`: the new page, made of, in order:
     - the breadcrumb line;
     - a blank line;
     - the heading line (`"# 📏 BR-F4-08 X"`);
     - a blank line;
     - `"**Status:** ⬜ to specify"`;
     - the template below its first `# ` line, unchanged but for its own `**Status:**` line, which is removed (every `## ` section is kept, in order);
     - a blank line, `"---"`, a blank line, then the footer line and a final newline.

2. `src/hscaffold/module/spec/page/navigation/link.py`
   - `class SpecPageNavigation`: the breadcrumb, the footer and the next link of the previous page (E-F4-01).
   - ClassVars: `SEPARATOR = " › "`, `FOOTER_SEPARATOR = " · "`, `PREVIOUS = "⬅️"`, `UP = "⬆️ [Up](README.md)"`, `NEXT = "➡️"`, `RULE = "---"`.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `breadcrumb(self, specs_root: Path, folder: Path, last: str) -> str`: one part per `README.md`, from `specs_root` down to `folder`. Each part is `"<icon> [<text>](<path>)"`, taken from the README's first `# <icon> <text>` line, with the path relative to `folder` (`"../../../README.md"` down to `"README.md"`). The parts and then `last` (`"📏 BR-F4-08 X"`) are joined with `" › "`. Raises `SESpecNavigationUnparsable`, naming the README, when one is missing or has no `# ` heading with an icon and a text.
   - `link(self, path: Path) -> str`: `"[<heading without its icon>](<file name>)"`, such as `"[BR-F4-07 Every use case has its flowchart](br-f4-07-every-use-case-has-its-flowchart.md)"`. Raises `SESpecNavigationUnparsable` when the page has no `# ` heading.
   - `footer(self, previous_link: Optional[str]) -> str`: `"⬅️ <previous_link> · ⬆️ [Up](README.md)"`, or `"⬆️ [Up](README.md)"` when `previous_link` is `None`.
   - `linked(self, text: str, path: Path, next_link: str) -> str`: the previous page's text, with `"➡️ <next_link>"` as the last part of its footer line, replacing a `➡️` part it already has. The footer line is the last non-empty line after the last `---` line, and holds `⬆️`. Raises `SESpecNavigationUnparsable`, naming `path` and the line, when there is no such footer.

3. `src/hscaffold/module/spec/page/navigation/contents.py`
   - `class SpecFolderContents`: the Contents table of a folder README.
   - ClassVars: `HEADING = "## Contents"`, `TABLE_HEADER = "| | ID | Page | Status |"`, `TABLE_RULE = "|---|---|---|---|"`, `STATUS = "⬜"`, `CELLS = 4`.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `ids(self, text: str, readme: Path) -> List[str]`: the IDs of the rows (their second cell), in order. Raises `SESpecContentsUnparsable`.
   - `added(self, text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`: the README text with the row `"| <icon> | <spec_id.text> | [<title>](<link>) | ⬜ |"` after the last row of the table of its `## Contents` section.
     - When the section has no table, a blank line, the header, the rule and the row are added at the end of the section, before the next `## ` heading or `---` line, or at the end of the text.
     - Raises `SESpecContentsUnparsable`, whose cause names `"<readme>:<line>"`, when there is no `## Contents` heading (line 1) or a row of the table does not have `CELLS` cells.

4. `src/hscaffold/module/spec/page/transaction.py`
   - `class SpecWriteTransaction`: writes a set of files, all or none.
   - ClassVars: `TEMPORARY_SUFFIX = ".hscaffold-tmp"`.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `write(self, texts: Mapping[Path, str]) -> None`: write every text as UTF-8 with its line endings unchanged, each first to a temporary sibling (`<name>.hscaffold-tmp`) and then moved with `os.replace`, in the order given.
     - When one write fails, the files already replaced get back their previous bytes, those that did not exist are removed, every temporary file is removed, and `SESpecPageUnwritable` is raised with the reason (the path and `type(error).__name__`).
     - It never creates a folder: a missing parent folder is a failure.

Exceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` from `hscaffold.exception.enums.ExitCode`:
- `SESpecContentsUnparsable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause names the README and the line to fix.
- `SESpecNavigationUnparsable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause names the file and the line.
- `SESpecPageUnwritable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause gives the reason.
- Existing ones: `SESpecTemplateSetUnreadable`, `SESpecTemplateNoSection`, `SESpecTemplateSectionRemoved`.

### <a id="k05"></a>K05: Tests of the page creation flow, one per acceptance criterion

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/page/creation/helpers.py`
- `tests/module/spec/page/creation/test_create.py`
- `tests/module/spec/page/creation/test_refusal.py`
- `tests/module/spec/page/creation/test_concurrency.py`

**Done when:** The four files exist and `uv run ruff check tests/module/spec/page/creation` passes. `uv run pytest tests/module/spec/page/creation -n 2` fails only because `hscaffold.module.spec.page.creation` and the modules it uses do not exist yet.

**Brief:**

Write the tests, before the code, of `SpecPageCreation`, the flow behind `hscaffold spec new` (ticket T3.06). They cover the acceptance criteria of `docs/tickets/T3.06/TICKET.md` on the interface pinned below.

Specifications applied:
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`
- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`
- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`
- BR-F4-06, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md`
- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`
- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`
- REQ-T01-03, `docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md`
- The budgets `docs/specs/05-non-functional/reliability-and-repeatability.md` and `docs/specs/05-non-functional/platforms.md`.

`helpers.py` holds the shared builders, imported by their full path (`from tests.module.spec.page.creation.helpers import ...`):
- a project in `tmp_path` with a valid `harness.yaml` (`modules.specs` true, as `tests/command/spec/test_init.py` writes it);
- `docs/specs/README.md` (`# 🏠 Demo specifications`), `02-functional/README.md` (`# 🧩 Functional capabilities`) and `02-functional/f04-specifications/README.md` (`# 📚 F4 Specifications`);
- `business-rules/README.md` with a Contents table of `BR-F4-01` to `BR-F4-07`, and the seven pages, each with a heading, a `---` and a footer;
- `06-decisions/README.md` with a `## Contents` section and no table;
- a snapshot of every file's bytes.

`test_create.py` (`TestCreate`):
- criterion 1: the new page is `BR-F4-08` and its name starts `br-f4-08-`;
- criterion 2: with `br-f4-03-*.md` deleted the ID is `BR-F4-08`; with page 08 created then deleted along with its Contents row, the next ID is `BR-F4-09`, because `ids.md` remembers 08;
- criterion 3: the page holds the template's sections in order, `**Status:** ⬜ to specify`, the breadcrumb and the footer `⬅️ [BR-F4-07 ...](br-f4-07-....md) · ⬆️ [Up](README.md)`; page 07 now links `➡️` to it; the README row `| 📏 | BR-F4-08 | [X](br-f4-08-<name>.md) | ⬜ |` is last;
- criterion 7: an override `.hscaffold/overrides/docs/specs/_templates/business-rule.md` gives the override's sections;
- a decision lands in `06-decisions/` as `D1`, file `d1-*.md`, and its README gets a table;
- the path returned uses `/`.

`test_refusal.py` (`TestRefusal`), each case leaving the tree unchanged byte for byte:
- criterion 5: `SESpecKindUnknown`, which lists the kinds, with `EXIT_CODE` 2;
- criterion 6: owner F9 with no folder raises `SESpecOwnerFolderMissing`, naming `docs/specs/02-functional/f09-<name>/business-rules`, and creates no folder;
- owner missing for br, owner given for d, and owner T01 for br each raise `SESpecOwnerInvalid`;
- criterion 8: a directory in place of `business-rules/ids.md` makes the write fail (`SESpecPageUnwritable`), nothing changes, and once the directory is removed the next run still gives `BR-F4-08`;
- a README with no `## Contents` raises `SESpecContentsUnparsable`, naming the line;
- `modules.specs` false raises `SESpecModuleOff`;
- `new` with no title raises `SESpecPageRequestInvalid`.

`test_concurrency.py` (`TestConcurrency`):
- criterion 4: two `SpecPageCreation` runs started together in two threads for br F4 give two different IDs (08 and 09), both pages exist, and both rows and both record lines are present;
- a held `.ids.lock` with `lock_timeout_s=0.2` raises `SESpecIdLockTimeout`, naming the holder, and writes nothing;
- a batch file of three pages gives three consecutive IDs in file order, and `new` prints three lines `<ID> <path>` (capture them with `capsys`).

Tests follow AGENT.md "Tests": one `Test<Subject>` class per file, no `__init__.py` and no mocks.

Interface (the tests and the code meet on it): `src/hscaffold/module/spec/page/creation.py`

`class SpecPageCreation(LifecycleFlow)`: the flow behind `hscaffold spec new` (UC-F4-02).

The base is `hscaffold.module.lifecycle.lifecycle.LifecycleFlow`. It gives:
- `__init__(roots, scope=None, console=None, logger=None)`;
- `_load_config() -> HarnessConfig`, which raises `SELifecycleConfigRefused`;
- `CONFIG_FILE = "harness.yaml"`;
- `console: TerminalConsole`, with `write(text: str) -> None`.

ClassVars:
- `COMMAND = "spec new"`
- `DEFAULT_FOLDER = "docs/specs"`
- `MODULE_KEY = "modules.specs"`
- `README = "README.md"`
- `OWNER_PATTERN = r"^(F[1-9][0-9]*|T[0-9]{2})$"`

`__init__(self, roots: ScopeRoots, folder: Optional[str] = None, lock_timeout_s: Optional[float] = None, catalog: Optional[SpecKindCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`
- It calls `super().__init__(roots, AiToolScope.PROJECT, console)` and then sets its own logger.
- Attributes: `root` (`roots.project`), `folder: str` (`DEFAULT_FOLDER` when `None`), `lock_timeout_s` and `catalog` (a new `SpecKindCatalog()` when `None`).

`owner_folder(self, kind: SpecKind, owner: Optional[str]) -> Path`: the folder the page goes in.
- For a kind with an owner: `<root>/<folder>/<kind.section>/<f or t><owner number zero-padded to 2>-*/<kind.folder>`, the one folder matching the glob. `"F4"` gives `02-functional/f04-*/business-rules`, and `"T01"` gives `03-technical/t01-*/requirements`.
- For a kind whose owner is `SpecOwnerKind.NONE`: `<root>/<folder>/<kind.section>`.
- Raises `SESpecOwnerInvalid` when the owner is `None` for a kind that needs one, is given for a kind that takes none, does not match `OWNER_PATTERN`, or is `T` for a functional kind or `F` for a technical one.
- Raises `SESpecOwnerFolderMissing` when no folder or kind folder exists. Its cause names the folder expected, relative to the root with `/`, such as `"docs/specs/02-functional/f09-<name>/business-rules"`.
- Creates no folder.

`create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`: create the pages in order, and return the ID text and the path relative to the project root with `/` of each, such as `("BR-F4-08", "docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-<name>.md")`.
- Before anything is locked, it:
  - loads `harness.yaml` (`SELifecycleConfigRefused`);
  - refuses `modules.specs` false (`SESpecModuleOff`);
  - refuses a folder that is empty or absolute, or holds a `.` or `..` segment (`SESpecFolderInvalid`);
  - resolves every kind with `catalog.find` (`SESpecKindUnknown`) and every owner folder.
- Then, under one `IdAllocationLock(<root>/<folder>, lock_timeout_s)` released whatever happens, for each request in order:
  - `SpecIdAllocator().next_id(kind, owner, owner folder)`;
  - `PageFileName().file_name(id, title)`;
  - `PageTemplateSource(root, folder).text(kind, config)`, then `.page(text, f"# {kind.icon} {id.text} {title}", breadcrumb, footer)`;
  - the breadcrumb from `SpecPageNavigation().breadcrumb(<root>/<folder>, owner folder, f"{kind.icon} {id.text} {title}")`;
  - the previous page: the page directly in the owner folder of the same kind and owner with the highest number below the new one (read with `SpecIdAllocator.parse`). Its link (`SpecPageNavigation.link`) goes into the footer (`SpecPageNavigation.footer`), and its text gets the new page's link (`SpecPageNavigation.linked`);
  - the README row from `SpecFolderContents().added(readme text, readme, kind.icon, id, title, file name)` of `<owner folder>/README.md`;
  - the record text from `RetiredIdRecord().render(owner folder, id)`;
  - then one `SpecWriteTransaction().write` of the page, the previous page, the README and `ids.md`, the record last, so that a failure writes nothing and takes no ID.
- Also raises `SESpecIdLockTimeout`, `SESpecContentsUnparsable` (also for a missing folder README), `SESpecNavigationUnparsable`, `SESpecIdRecordUnreadable`, `SESpecPageUnwritable` (also when the page file already exists), `SESpecPageRequestInvalid`, and the template errors of `PageTemplateSource.text`.

`new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`:
- builds the requests: one `SpecPageRequest(kind=kind, owner=owner, title=title)`, or `PageBatchFile().read(<root>/<batch>)`;
- calls `create_all`;
- prints `"<ID> <path>"` per page with `console.write`;
- returns `ExitCode.SUCCESS`.
- Raises `SESpecPageRequestInvalid` (exit 2) when both a batch and a kind or title are given, when neither is given, when the kind has no title, or when the model refuses the request. Also raises the errors of `create_all`.

Collaborators, written by other tasks of this ticket:
- `hscaffold.module.spec.page.kind.catalog.SpecKindCatalog(folder=None)`, with `kinds()` and `find(code) -> SpecKind`. The kinds are uc, fl, br, e, s, req, i, d, q. br has the icon 📏, the section `02-functional`, the folder `business-rules` and digits 2. d has the icon 📜, the section `06-decisions`, no folder, owner none and digits 1.
- `hscaffold.module.spec.id.lock.IdAllocationLock(folder, timeout_s=None, poll_interval_s=None)`, with `acquire()`, `release()`, `holder()` and `FILE_NAME = ".ids.lock"`.
- `hscaffold.module.spec.id.record.RetiredIdRecord()`, with `read(folder)`, `render(folder, spec_id)` and `FILE_NAME = "ids.md"`.
- `hscaffold.module.spec.id.allocator.SpecIdAllocator()`, with `parse(text, kind, owner) -> Optional[SpecId]` and `next_id(kind, owner, folder) -> SpecId`.
- `hscaffold.module.spec.page.name.PageFileName()`, with `file_name(spec_id, title) -> str`.
- `hscaffold.module.spec.page.batch.PageBatchFile()`, with `read(path) -> List[SpecPageRequest]`.
- `hscaffold.module.spec.page.template.PageTemplateSource(root, folder)`, with `text(kind, config)` and `page(template_text, heading, breadcrumb, footer)`.
- `hscaffold.module.spec.page.navigation.link.SpecPageNavigation()`, with `breadcrumb`, `link`, `footer` and `linked`.
- `hscaffold.module.spec.page.navigation.contents.SpecFolderContents()`, with `ids` and `added`.
- `hscaffold.module.spec.page.transaction.SpecWriteTransaction()`, with `write(texts)`.
- The models `SpecKind`, `SpecOwnerKind`, `SpecId` and `SpecPageRequest` of `hscaffold.model.spec.{kind,id,page}`.

Exceptions, from `hscaffold.module.spec.exception`. Each takes `(cause, action)`, and `EXIT_CODE` is shown in brackets:
- `SESpecContentsUnparsable` (FAILURE)
- `SESpecIdLockTimeout` (FAILURE)
- `SESpecIdRecordUnreadable` (FAILURE)
- `SESpecKindCatalogUnreadable` (FAILURE)
- `SESpecKindUnknown` (USAGE)
- `SESpecNavigationUnparsable` (FAILURE)
- `SESpecOwnerFolderMissing` (USAGE)
- `SESpecOwnerInvalid` (USAGE)
- `SESpecPageRequestInvalid` (USAGE)
- `SESpecPageUnwritable` (FAILURE)
- the existing `SESpecModuleOff` and `SESpecFolderInvalid`.

### <a id="k06"></a>K06: Tests of the hscaffold spec new command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/command/spec/test_new.py`
- `tests/command/spec/test_spec.py`

**Done when:** Both files exist and `uv run ruff check tests/command/spec` passes. `uv run pytest tests/command/spec -n 2` fails only because `hscaffold.command.spec.new` does not exist yet and `new` is not registered.

**Brief:**

Write the tests, before the code, of the command `hscaffold spec new` of ticket T3.06, run through `HscaffoldCommand().application()` and `ErrorReport().guard` exactly as `tests/command/spec/test_init.py` does: a `tmp_path` project, `monkeypatch.chdir`, `HOME` and `USERPROFILE`, and the `ENVIRONMENT` without colour.

Update `tests/command/spec/test_spec.py` so that the spec group also holds `new`, with its pinned help, and `spec --help` lists it.

Specifications applied:
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: the trigger, "Commands and configuration", "Terminal screens" (one line `<ID> <path>` per page), and error flows 2a, 2b and 2c (exit code 2).
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.
- The repository layout, `docs/specs/03-technical/repository-layout.md`: `command/` holds no logic.
- AGENT.md, "The rule that is reversed".

The project fixture holds a valid `harness.yaml` and a specs tree with `docs/specs/02-functional/f04-specifications/business-rules/README.md`. That README has a Contents table and the pages up to `BR-F4-07`, each with its footer, under READMEs with headings, as in the tests of `tests/module/spec/page/creation/`. Build it in the test class's own private helpers.

Cover:
- `spec new br --owner F4 --title X` exits 0, prints exactly `BR-F4-08 docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-<name>.md`, and the file exists;
- an unknown kind exits 2, the output lists `uc, fl, br, e, s, req, i, d, q`, and nothing is written;
- owner F9 exits 2, names the folder expected and creates none;
- no `--title` exits 2;
- `--batch pages.json` with three pages prints three lines with consecutive IDs;
- `--folder` other than `docs/specs` is used;
- the command class holds no logic: `SpecNewCommand.NAME == "new"` and the pinned helps.

Tests follow AGENT.md "Tests": one `Test<Subject>` class per file, no `__init__.py` and no mocks.

Interface (the tests and the code meet on it): `src/hscaffold/command/spec/new.py`

`class SpecNewCommand(LifecycleCommand)`: the command class of `hscaffold spec new`.
- The base is `hscaffold.command.lifecycle.LifecycleCommand`. It gives `NAME`, `HELP`, `_roots() -> ScopeRoots` (of `Path.cwd()` and `Path.home()`), `_leave(ctx: typer.Context, code: ExitCode) -> None`, the abstract `callback()` and `register(app: typer.Typer) -> None`.
- The class holds no logic: no branch, loop, `try`, `with` or comprehension.

ClassVars:
- `NAME = "new"`
- `HELP = "Create a specification page with its next free ID."`
- `KIND_HELP = "Kind of the page: uc, fl, br, e, s, req, i, d or q."`
- `OWNER_HELP = "Capability that owns the page, F<n> or T<nn>, none for d and q."`
- `TITLE_HELP = "Title of the page."`
- `BATCH_HELP = "JSON file with one object (kind, owner, title) per page."`
- `FOLDER_HELP = "Folder of the specifications, docs/specs when omitted."`

Methods:
- `__init__(self, logger: Optional[Logger] = None) -> None`: calls `super().__init__()` and then sets `self.logger = logger if logger else getLogger(__name__)`.
- `callback(self) -> Callable[..., None]`: returns `self.new`.
- `new(self, ctx: typer.Context, kind: Annotated[Optional[str], typer.Argument(help=SpecNewCommand.KIND_HELP)] = None, owner: Annotated[Optional[str], typer.Option("--owner", help=SpecNewCommand.OWNER_HELP)] = None, title: Annotated[Optional[str], typer.Option("--title", help=SpecNewCommand.TITLE_HELP)] = None, batch: Annotated[Optional[str], typer.Option("--batch", help=SpecNewCommand.BATCH_HELP)] = None, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecNewCommand.FOLDER_HELP)] = None) -> None`. Its body logs at debug, runs `code = SpecPageCreation(self._roots(), folder).new(kind, owner, title, batch)`, then `self._leave(ctx, code)`.

`src/hscaffold/command/spec/spec.py`: `SpecCommand.add_to` also runs `SpecNewCommand().register(group)`, after `SpecInitCommand`.

The command line:
- `hscaffold spec new <kind> --owner <owner> --title "<title>" [--batch <file.json>] [--folder <path>]` prints `"<ID> <path>"` per page, with `/` separators.
- Exit code 0 on success.
- Exit code 2 for an unknown kind (the cause lists the kinds), a malformed owner or an owner with no folder (the cause names the folder expected), a missing title, or a bad batch file.
- Exit code 1 for a failed write, an unparsable Contents or navigation, or a lock timeout.
- The exceptions reach `ErrorReport.guard` of `HscaffoldCommand`, which prints their cause and action and exits with their `EXIT_CODE`.

Built on `hscaffold.module.spec.page.creation.SpecPageCreation(roots: ScopeRoots, folder: Optional[str] = None, lock_timeout_s: Optional[float] = None, catalog=None, console=None, logger=None)`, with `.new(kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`.

### <a id="k07"></a>K07: Pydantic models of the specification kind, ID and page request

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K10](#k10), [K11](#k11), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/spec/kind/__init__.py`
- `src/hscaffold/model/spec/kind/enums.py`
- `src/hscaffold/model/spec/kind/kind.py`
- `src/hscaffold/model/spec/kind/exception/__init__.py`
- `src/hscaffold/model/spec/kind/exception/spec_kind_exceptions.py`
- `src/hscaffold/model/spec/id/__init__.py`
- `src/hscaffold/model/spec/id/id.py`
- `src/hscaffold/model/spec/id/exception/__init__.py`
- `src/hscaffold/model/spec/id/exception/spec_id_exceptions.py`
- `src/hscaffold/model/spec/page/__init__.py`
- `src/hscaffold/model/spec/page/request.py`
- `src/hscaffold/model/spec/page/exception/__init__.py`
- `src/hscaffold/model/spec/page/exception/spec_page_request_exceptions.py`

**Done when:** `uv run pytest tests/model/spec -n 2`, `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass, and `uv run ruff check src/hscaffold/model/spec` passes.

**Brief:**

Write the three Pydantic models and the enum of ticket T3.06 in `src/hscaffold/model/spec/`, exactly as pinned below, so that the tests of K01 in `tests/model/spec/` pass.

Follow the model of the existing `src/hscaffold/model/spec/template/template.py`: its banners, its validators with `cls._stripped(cls, value)`, and its exception file `model/spec/template/exception/spec_template_exceptions.py` with its `__init__.py`.

Specifications applied:
- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`
- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`
- D25, `docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md`
- The repository layout, `docs/specs/03-technical/repository-layout.md`, and D37: Pydantic models, never dataclasses. `model` imports only `hscaffold.model` and `hscaffold.exception` and never logs. No `@classmethod`.

AGENT.md also applies: Google docstrings with `Attributes:`, `Args:`, `Returns:` and `Raises:`; kebab-case enum values (D38); messages `Invalid <field>: {value!r}.` then `Must be ...`; British English.

Interface (the tests and the code meet on it): Package `hscaffold.model.spec`, with an `__init__.py` in each new folder.

Rules for every model (D37, AGENT.md "Pydantic models"):
- `model` imports only `hscaffold.model` and `hscaffold.exception`, and never logs.
- No `@classmethod`.
- Validators are named `validate_<field>`, use `mode="before"`, and raise the field's own exception with `(cause: str, action: str)`.
- Every model has `ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)`.
- Strings are stripped and an empty one is refused. `None` becomes the default where there is one. A `bool` is refused where an `int` is expected.

1. `src/hscaffold/model/spec/kind/enums.py`
   - `@unique class SpecOwnerKind(StrEnum)`: `FUNCTIONAL = "functional"`, `NONE = "none"`, `TECHNICAL = "technical"`.

2. `src/hscaffold/model/spec/kind/kind.py`
   - `class SpecKind(BaseModel)`: one kind of page of the catalogue `kinds.yaml`.
   - ClassVars:
     - `CODE_PATTERN = r"^[a-z]+$"`
     - `PREFIX_PATTERN = r"^[A-Z]+$"`
     - `TEMPLATE_PATTERN = r"^[a-z0-9]+(-[a-z0-9]+)*$"`
     - `DIGITS_MIN = 1`
     - `DIGITS_MAX = 4`
   - Fields:
     - `code: str`, such as `"br"`
     - `prefix: str`, such as `"BR"`
     - `template: str`: the template id of `templates.yaml`, such as `"business-rule"`
     - `icon: str`: non-empty, such as `"📏"`
     - `section: str`: a relative path below the specifications folder, with `/` separators, such as `"02-functional"`. It holds no `\`, starts with no `/`, has no drive letter and no empty, `.` or `..` segment.
     - `folder: Optional[str] = None`: one folder name matching `TEMPLATE_PATTERN` below the owner folder, such as `"business-rules"`. `None` when the pages sit in the section folder.
     - `owner: SpecOwnerKind`
     - `digits: int = 2`: the minimum width of the number, in `[DIGITS_MIN, DIGITS_MAX]`.
   - `@model_validator(mode="after")`: an owner `FUNCTIONAL` or `TECHNICAL` needs a folder, and `NONE` needs `folder` to be `None`. Otherwise it raises `SESpecKindInvalidFolder`.
   - Exceptions, in `src/hscaffold/model/spec/kind/exception/spec_kind_exceptions.py`, re-exported by `exception/__init__.py` in a sorted `__all__`:
     - `SEInvalidSpecKindException(SEInvalidModelException)` first;
     - then, each a subclass of it: `SESpecKindInvalidCode`, `SESpecKindInvalidDigits`, `SESpecKindInvalidFolder`, `SESpecKindInvalidIcon`, `SESpecKindInvalidOwner`, `SESpecKindInvalidPrefix`, `SESpecKindInvalidSection`, `SESpecKindInvalidTemplate`.

3. `src/hscaffold/model/spec/id/id.py`
   - `class SpecId(BaseModel)`: one specification ID (E-F4-02).
   - ClassVars:
     - `PREFIX_PATTERN = r"^[A-Z]+$"`
     - `OWNER_PATTERN = r"^(F[1-9][0-9]*|T[0-9]{2})$"`
     - `NUMBER_MIN = 1`
     - `DIGITS_MIN = 1`
     - `DIGITS_MAX = 4`
   - Fields: `prefix: str`, `owner: Optional[str] = None`, `number: int` (at least `NUMBER_MIN`, `bool` refused), `digits: int = 2` (in `[DIGITS_MIN, DIGITS_MAX]`).
   - Properties, under the public banner:
     - `text -> str`: the prefix, the owner when there is one, and the number zero-padded to `digits`, joined with `-`. `SpecId(prefix="BR", owner="F4", number=8).text == "BR-F4-08"`, `SpecId(prefix="D", number=25, digits=1).text == "D25"`, `SpecId(prefix="REQ", owner="T01", number=3).text == "REQ-T01-03"`.
     - `slug -> str`: `text` lower-cased, such as `"br-f4-08"` or `"d25"`.
   - Exceptions, in `src/hscaffold/model/spec/id/exception/spec_id_exceptions.py`, re-exported in a sorted `__all__`: `SEInvalidSpecIdException(SEInvalidModelException)` first, then `SESpecIdInvalidDigits`, `SESpecIdInvalidNumber`, `SESpecIdInvalidOwner`, `SESpecIdInvalidPrefix`.

4. `src/hscaffold/model/spec/page/request.py`
   - `class SpecPageRequest(BaseModel)`: one page to create, from the command line or one object of a batch file.
   - Fields:
     - `kind: str`: stripped, lower-cased, non-empty.
     - `owner: Optional[str] = None`: stripped and upper-cased. An empty string becomes `None`.
     - `title: str`: stripped, non-empty, one line. A value holding `\n` or `\r` is refused.
   - Exceptions, in `src/hscaffold/model/spec/page/exception/spec_page_request_exceptions.py`, re-exported in a sorted `__all__`: `SEInvalidSpecPageRequestException(SEInvalidModelException)` first, then `SESpecPageRequestInvalidKind`, `SESpecPageRequestInvalidOwner`, `SESpecPageRequestInvalidTitle`.

### <a id="k08"></a>K08: Errors of page creation in the SESpecError family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | [K09](#k09), [K10](#k10), [K11](#k11), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/exception/spec_errors.py`
- `src/hscaffold/module/spec/exception/__init__.py`

**Done when:** `uv run pytest tests/convention -n 2` and `uv run pytest tests/module/spec/folder tests/module/spec/template -n 2` pass, `uv run ruff check src/hscaffold/module/spec/exception` passes, and `python3 -c "from hscaffold.module.spec.exception import SESpecKindUnknown, SESpecPageUnwritable"` runs under `uv run`.

**Brief:**

Add the errors of page creation (ticket T3.06) to the existing `SESpecError` family in `src/hscaffold/module/spec/exception/spec_errors.py`, and re-export them from its `__init__.py` in the sorted `__all__`.

Exit codes follow UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: an unknown kind, an owner with no folder and a usage error give 2 (`ExitCode.USAGE`), and other failures give 1 (`ExitCode.FAILURE`). Also see BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`, and BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`.

Keep `SESpecError` first and the other classes sorted by name, as the existing file does, each with a Google docstring (`Raised when ...`) and its `Attributes:` `EXIT_CODE`. Update the docstring of `SESpecError` to say it covers the folder and its pages.

AGENT.md, "Exceptions", and the convention rules `exception-shape`, `exception-exports` and `attribute-docs` apply. The tests that use these exceptions are those of K02 to K05.

Interface (the tests and the code meet on it): `src/hscaffold/module/spec/exception/spec_errors.py` holds the existing `SESpecError(SEError)` family. Every exception takes `(cause: str, action: str)`, like every `SEException`, and has an `EXIT_CODE: ClassVar[ExitCode]` from `hscaffold.exception.enums`.

Add these, each a subclass of `SESpecError`, sorted by name among the existing ones:
- `SESpecContentsUnparsable`, `EXIT_CODE = ExitCode.FAILURE`: the Contents of a folder README is missing or cannot be parsed. The cause names the README and the line to fix.
- `SESpecIdLockTimeout`, `EXIT_CODE = ExitCode.FAILURE`: the ID lock is still held after the timeout. The cause names the holder.
- `SESpecIdRecordUnreadable`, `EXIT_CODE = ExitCode.FAILURE`: the record of given IDs, `ids.md`, cannot be read.
- `SESpecKindCatalogUnreadable`, `EXIT_CODE = ExitCode.FAILURE`: `kinds.yaml` is missing, unreadable, not YAML or invalid.
- `SESpecKindUnknown`, `EXIT_CODE = ExitCode.USAGE`: the kind is not in the catalogue. The cause lists every known kind code.
- `SESpecNavigationUnparsable`, `EXIT_CODE = ExitCode.FAILURE`: a README heading of the breadcrumb, or the heading or footer of the previous page, cannot be parsed. The cause names the file and the line.
- `SESpecOwnerFolderMissing`, `EXIT_CODE = ExitCode.USAGE`: the owner's folder or its kind folder does not exist. The cause names the folder expected.
- `SESpecOwnerInvalid`, `EXIT_CODE = ExitCode.USAGE`: the owner is missing, malformed or of the wrong type for the kind, or is given for a kind that takes none.
- `SESpecPageRequestInvalid`, `EXIT_CODE = ExitCode.USAGE`: there is no kind or no title, both a page and `--batch` are given, the batch file is unreadable or invalid, the model refuses the request, or the title gives an empty file name.
- `SESpecPageUnwritable`, `EXIT_CODE = ExitCode.FAILURE`: a file of the creation cannot be written, or the page file already exists. The cause gives the reason.

`src/hscaffold/module/spec/exception/__init__.py` re-exports every one of them, with the existing ones, in a sorted `__all__`.

### <a id="k09"></a>K09: ID allocation: lock, record of given IDs and allocator

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K07](#k07), [K08](#k08) | [K12](#k12), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/id/__init__.py`
- `src/hscaffold/module/spec/id/lock.py`
- `src/hscaffold/module/spec/id/record.py`
- `src/hscaffold/module/spec/id/allocator.py`

**Done when:** `uv run pytest tests/module/spec/id -n 2`, `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass, and `uv run ruff check src/hscaffold/module/spec/id` passes.

**Brief:**

Write the ID allocation of ticket T3.06 in `src/hscaffold/module/spec/id/`, exactly as pinned below, so that the tests of K02 in `tests/module/spec/id/` pass.

Specifications applied:
- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`
- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`: IDs are never reused, and a record is kept beside the folder README (the Proposed option, taken by this ticket).
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: steps 3 and 4, flow 4a, error flow 3a and the non-functional notes.
- The budgets `docs/specs/05-non-functional/reliability-and-repeatability.md` and `docs/specs/05-non-functional/platforms.md`: the lock must work on Windows, macOS and Linux, so use only `os.open` with `O_CREAT | O_EXCL`, never `fcntl` or `msvcrt`.

AGENT.md applies:
- one class per file, the two banners, async after sync;
- the logger last and stored by the class itself;
- every function logs (DEBUG for steps, INFO for what was done, ERROR just before each raise);
- lazy log arguments;
- `encoding="utf-8"`;
- messages one sentence per line with `# noqa: E501`;
- no module-level code; `typing` generics, no `|` unions;
- Google docstrings;
- British English.

Interface (the tests and the code meet on it): Package `hscaffold.module.spec.id`, in `src/hscaffold/module/spec/id/__init__.py`.

Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.

Built on:
- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder: Optional[str]`, `owner: SpecOwnerKind` and `digits: int = 2`.
- `hscaffold.model.spec.kind.enums.SpecOwnerKind`: `FUNCTIONAL`, `NONE`, `TECHNICAL`.
- `hscaffold.model.spec.id.id.SpecId`, with the fields `prefix: str`, `owner: Optional[str] = None`, `number: int` and `digits: int = 2`, and the properties `text` (`"BR-F4-08"`, `"D25"`) and `slug` (`"br-f4-08"`).

1. `src/hscaffold/module/spec/id/lock.py`
   - `class IdAllocationLock`: the lock of the ID allocation of one specifications folder. It is a file created exclusively (`os.open` with `O_CREAT | O_EXCL | O_WRONLY`), safe across processes and threads.
   - ClassVars: `FILE_NAME = ".ids.lock"`, `TIMEOUT_S = 10.0`, `POLL_INTERVAL_S = 0.05`.
   - `__init__(self, folder: Path, timeout_s: Optional[float] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None) -> None`. Attributes: `folder`, `path` (`folder / FILE_NAME`), `timeout_s` (defaults to `TIMEOUT_S`), `poll_interval_s` (defaults to `POLL_INTERVAL_S`), and `held: bool` (`False` until acquired).
   - `holder(self) -> Optional[str]`: the text of the lock file, `"pid <pid> on <host> since <UTC ISO time>"`, or `None` when the lock is free.
   - `acquire(self) -> None`: create the lock file with the holder text, retrying every `poll_interval_s` up to `timeout_s`. Raises `SESpecIdLockTimeout`, whose cause names the holder, when the lock is still held.
   - `release(self) -> None`: remove the lock file when this instance holds it. Otherwise it does nothing. It is safe to call twice.

2. `src/hscaffold/module/spec/id/record.py`
   - `class RetiredIdRecord`: the record of every ID that `spec new` gave in a folder, kept beside the folder README, so that the ID of a deleted page is never reused (BR-F4-02).
   - ClassVars: `FILE_NAME = "ids.md"`, and `HEADER: str`, the text written above the list: a `# ` heading line, a blank line, one sentence saying the file is written by `hscaffold spec new` and must not be edited, and a blank line.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `read(self, folder: Path) -> List[str]`: the ID texts listed in `folder / FILE_NAME`, one line `- <ID>` each, in file order. `[]` when the file does not exist. Raises `SESpecIdRecordUnreadable` when the file cannot be read or is not UTF-8.
   - `render(self, folder: Path, spec_id: SpecId) -> str`: the text of the record with the line `- <spec_id.text>` appended, with `HEADER` first when the file does not exist yet. Writes nothing. Raises `SESpecIdRecordUnreadable`.

3. `src/hscaffold/module/spec/id/allocator.py`
   - `class SpecIdAllocator`: the next free ID of a kind and owner (E-F4-02, BR-F4-02).
   - `__init__(self, record: Optional[RetiredIdRecord] = None, logger: Optional[Logger] = None) -> None`. `record` defaults to a new `RetiredIdRecord()`.
   - `parse(self, text: str, kind: SpecKind, owner: Optional[str]) -> Optional[SpecId]`: the ID that starts `text`, read without regard to case, when it is of the kind and owner. `text` is an ID (`"BR-F4-07"`) or a file name (`"br-f4-07-x.md"`).
     - The number must be followed by the end of the text or by a character that is not a letter or a digit.
     - `"BR-F4-07"` for kind br and owner F5 gives `None`. `"D25"` and `"d25-x.md"` give `D25` for kind d with owner `None`.
     - The `SpecId` returned has `digits=kind.digits`. Returns `None` when nothing matches.
   - `next_id(self, kind: SpecKind, owner: Optional[str], folder: Path) -> SpecId`: the highest number of the kind and owner plus one, or 1 when there is none, read from:
     - (a) the file names directly in `folder`, and in every sub-folder when `kind.owner` is `SpecOwnerKind.NONE`;
     - (b) `RetiredIdRecord.read(folder)`;
     - (c) every ID of the kind and owner written in `folder / "README.md"`, when it exists.
     - It never returns a number those hold. It only reads, and takes no lock: the caller holds an `IdAllocationLock`. Raises `SESpecIdRecordUnreadable`.

Exceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family of `src/hscaffold/module/spec/exception/spec_errors.py`). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` ClassVar from `hscaffold.exception.enums.ExitCode`:
- `SESpecIdLockTimeout(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`: the ID lock is still held after the timeout. The cause names the holder.
- `SESpecIdRecordUnreadable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`: the record `ids.md` cannot be read.

### <a id="k10"></a>K10: Kind catalogue, page file name and batch file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K07](#k07), [K08](#k08) | [K12](#k12), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/page/__init__.py`
- `src/hscaffold/module/spec/page/kind/__init__.py`
- `src/hscaffold/module/spec/page/kind/catalog.py`
- `src/hscaffold/module/spec/page/kind/kinds.yaml`
- `src/hscaffold/module/spec/page/name.py`
- `src/hscaffold/module/spec/page/batch.py`

**Done when:** `uv run pytest tests/module/spec/page/kind tests/module/spec/page/test_name.py tests/module/spec/page/test_batch.py -n 2`, `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass, and `uv run ruff check src/hscaffold/module/spec/page` passes.

**Brief:**

Write the kind catalogue with its data `kinds.yaml`, the file name of a new page and the batch file reader of ticket T3.06, exactly as pinned below, so that the tests of K03 pass.

Model the catalogue reader on `src/hscaffold/module/spec/template/set.py`, which reads `templates.yaml`. The kinds are data, so they go in YAML with kebab-case keys (AGENT.md "Data and enums", D38), never in Python.

Specifications applied:
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: the preconditions (kinds and owners), step 5, flow 1a, error flow 2b and the non-functional notes (file names valid on every system, at most 100 characters).
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.
- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`.
- D25, `docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md`.
- The platforms budget, `docs/specs/05-non-functional/platforms.md`.

The kind nfr is left out because no template is shipped for it. This is an assumption of the plan.

AGENT.md applies:
- one class per file;
- the logger last;
- every function logs, and ERROR comes before each raise;
- `encoding="utf-8"`;
- messages one sentence per line;
- Google docstrings;
- no module-level code.

Interface (the tests and the code meet on it): Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.

Built on:
- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder: Optional[str] = None`, `owner: SpecOwnerKind` and `digits: int = 2`.
- `hscaffold.model.spec.kind.enums.SpecOwnerKind`: `FUNCTIONAL = "functional"`, `NONE = "none"`, `TECHNICAL = "technical"`.
- `hscaffold.model.spec.id.id.SpecId`, with the fields `prefix`, `owner: Optional[str] = None`, `number: int` and `digits: int = 2`, and the properties `text` (`"BR-F4-08"`) and `slug` (`"br-f4-08"`).
- `hscaffold.model.spec.page.request.SpecPageRequest`, with the fields `kind: str`, `owner: Optional[str] = None` and `title: str`. It raises the `SEInvalidSpecPageRequestException` family.
- `hscaffold.module.spec.template.set.SpecTemplateSet().entries()`.

1. `src/hscaffold/module/spec/page/kind/catalog.py`, with its data `src/hscaffold/module/spec/page/kind/kinds.yaml`
   - `class SpecKindCatalog`: the catalogue of the kinds of page, read from `kinds.yaml`.
   - ClassVars: `CATALOG_FILE = "kinds.yaml"`, `LIST_KEY = "kinds"`.
   - `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `folder` defaults to the folder of `catalog.py`.
   - `kinds(self) -> List[SpecKind]`: the entries in file order. Raises `SESpecKindCatalogUnreadable` when the file is missing, cannot be read, is not YAML, is not a mapping with a list under `kinds`, holds an entry `SpecKind` refuses, or holds two entries that share a code or a prefix.
   - `find(self, code: str) -> SpecKind`: the kind whose code is `code`, stripped and lower-cased. Raises `SESpecKindUnknown`, whose cause lists every code of the catalogue in file order, joined with `", "`: `uc, fl, br, e, s, req, i, d, q`. Also raises `SESpecKindCatalogUnreadable`.
   - `kinds.yaml` holds a list under `kinds`. Each entry has the keys `code`, `prefix`, `template`, `icon`, `section`, `folder`, `owner` and `digits`, in this order:

     | code | prefix | template | icon | section | folder | owner | digits |
     | --- | --- | --- | --- | --- | --- | --- | --- |
     | uc | UC | use-case | 📝 | 02-functional | use-cases | functional | 2 |
     | fl | FL | flow | 🔀 | 02-functional | flows | functional | 2 |
     | br | BR | business-rule | 📏 | 02-functional | business-rules | functional | 2 |
     | e | E | entity | 🗃️ | 02-functional | data | functional | 2 |
     | s | S | screen | 🖥️ | 02-functional | screens | functional | 2 |
     | req | REQ | requirement | 📌 | 03-technical | requirements | technical | 2 |
     | i | I | interface | 🔌 | 03-technical | interfaces | technical | 2 |
     | d | D | decision | 📜 | 06-decisions | null | none | 1 |
     | q | Q | question | ❓ | 07-questions | null | none | 1 |

2. `src/hscaffold/module/spec/page/name.py`
   - `class PageFileName`: the file name of a new page, valid on Windows, macOS and Linux.
   - ClassVars: `SUFFIX = ".md"`, `NAME_CHARS_MAX = 100`.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `slug(self, title: str) -> str`: the title folded to ASCII (`unicodedata` NFKD, with what is not ASCII dropped) and lower-cased. Every run of characters outside `[a-z0-9]` becomes one `-`, and `-` is stripped at both ends. `"Copies are masked"` gives `"copies-are-masked"`, and `"A page keeps its template's sections"` gives `"a-page-keeps-its-template-s-sections"`.
   - `file_name(self, spec_id: SpecId, title: str) -> str`: `"<spec_id.slug>-<slug(title)>.md"`. When it is longer than `NAME_CHARS_MAX` characters with its suffix, the slug is cut at its last `-` that keeps it within the limit (a hard cut when there is none). `SpecId BR-F4-08` with `"Copies are masked"` gives `"br-f4-08-copies-are-masked.md"`. Raises `SESpecPageRequestInvalid` when `slug(title)` is empty.

3. `src/hscaffold/module/spec/page/batch.py`
   - `class PageBatchFile`: the batch file of `--batch`, a JSON list with one object per page.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `read(self, path: Path) -> List[SpecPageRequest]`: the requests in file order. Each object `{"kind", "owner", "title"}` is validated by `SpecPageRequest.model_validate`. Raises `SESpecPageRequestInvalid` when the file is missing, cannot be read, is not UTF-8, is not JSON or is not a non-empty list, or when an object is refused. The cause then names the object's index.

Exceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` from `hscaffold.exception.enums.ExitCode`:
- `SESpecKindCatalogUnreadable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`.
- `SESpecKindUnknown(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`. The cause lists every known kind code.
- `SESpecPageRequestInvalid(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`.

### <a id="k11"></a>K11: Page template source, navigation, Contents and the write transaction

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K07](#k07), [K08](#k08) | [K12](#k12), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/page/template.py`
- `src/hscaffold/module/spec/page/transaction.py`
- `src/hscaffold/module/spec/page/navigation/__init__.py`
- `src/hscaffold/module/spec/page/navigation/link.py`
- `src/hscaffold/module/spec/page/navigation/contents.py`

**Done when:** `uv run pytest tests/module/spec/page/test_template.py tests/module/spec/page/test_transaction.py tests/module/spec/page/navigation -n 2`, `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass, and `uv run ruff check src/hscaffold/module/spec/page` passes.

**Brief:**

Write how a new page's text, its navigation and its Contents row are built, and how a set of files is written all or none (ticket T3.06), exactly as pinned below, so that the tests of K04 pass.

Reuse what T3.05 built rather than copying it. `SpecFolder.render` in `src/hscaffold/module/spec/folder/folder.py` shows how to render a template with `TemplateRenderer`, merge the override with `OverrideFolder.merge_all`, and check it with `TemplateSectionCheck`.

Specifications applied:
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: steps 2, 6 and 7, error flows 6b and 7a, and the postconditions.
- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`.
- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`.
- BR-F4-06, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md`.
- REQ-T01-03, `docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md`.
- The budgets `docs/specs/05-non-functional/reliability-and-repeatability.md` and `docs/specs/05-non-functional/platforms.md`: `os.replace`, and no POSIX-only call.

The file `src/hscaffold/module/spec/page/__init__.py` belongs to K10, which runs in the same wave: do not create it.

AGENT.md applies:
- one class per file, whose stems differ within the folder;
- the logger last;
- every function logs, and ERROR comes before each raise;
- no file content is logged, only paths and counts;
- `encoding="utf-8"`;
- Google docstrings;
- no module-level code.

Interface (the tests and the code meet on it): Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.

Built on:
- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder`, `owner` and `digits`.
- `hscaffold.model.spec.id.id.SpecId`, with the properties `text` and `slug`.
- `hscaffold.module.spec.template.set.SpecTemplateSet`, with `entries()` and `templates()`.
- `hscaffold.module.spec.template.section.check.TemplateSectionCheck`, with `check(template: SpecTemplate, text: str, source: str) -> None`.
- `hscaffold.managed.template.template.TemplateRenderer(templates)`, with `.render(template_id, config).text`.
- `hscaffold.managed.override.folder.OverrideFolder(root)`, with `.merge_all(rendered: Mapping[str, str]) -> OverrideReport` (fields `merged`, `applied`) and `DEFAULT_FOLDER = ".hscaffold/overrides"`.
- `hscaffold.model.config.harness.config.config.HarnessConfig`.

1. `src/hscaffold/module/spec/page/template.py`
   - `class PageTemplateSource`: the template of a kind (the project's override if there is one, else the shipped one, BR-F4-06), and the text of a new page built from it.
   - ClassVars: `TEMPLATES_FOLDER = "_templates"`, `STATUS_PREFIX = "**Status:**"`, `STATUS = "⬜ to specify"`.
   - `__init__(self, root: Path, folder: str, template_set: Optional[SpecTemplateSet] = None, section_check: Optional[TemplateSectionCheck] = None, logger: Optional[Logger] = None) -> None`. `root` is the project root. `folder` is the specifications folder relative to it, with `/` separators (`"docs/specs"`).
   - `text(self, kind: SpecKind, config: HarnessConfig) -> str`:
     - the shipped template whose id is `kind.template`, rendered with `TemplateRenderer(template_set.templates()).render(id, config).text`;
     - merged through `OverrideFolder(root).merge_all({f"{folder}/_templates/{id}.md": text})`, so that an override file at `.hscaffold/overrides/<folder>/_templates/<id>.md` replaces the shipped text;
     - an override that applies is checked with `section_check.check(entry, merged text, f".hscaffold/overrides/{folder}/_templates/{id}.md")`.
     - Raises `SESpecTemplateSetUnreadable` (also when no entry has the id), `SETemplateNotFound`, `SETemplateVariableMissing`, `SETemplateVariableInvalid`, `SESpecTemplateNoSection` and `SESpecTemplateSectionRemoved`.
   - `page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`: the new page, made of, in order:
     - the breadcrumb line;
     - a blank line;
     - the heading line (`"# 📏 BR-F4-08 X"`);
     - a blank line;
     - `"**Status:** ⬜ to specify"`;
     - the template below its first `# ` line, unchanged but for its own `**Status:**` line, which is removed (every `## ` section is kept, in order);
     - a blank line, `"---"`, a blank line, then the footer line and a final newline.

2. `src/hscaffold/module/spec/page/navigation/link.py`
   - `class SpecPageNavigation`: the breadcrumb, the footer and the next link of the previous page (E-F4-01).
   - ClassVars: `SEPARATOR = " › "`, `FOOTER_SEPARATOR = " · "`, `PREVIOUS = "⬅️"`, `UP = "⬆️ [Up](README.md)"`, `NEXT = "➡️"`, `RULE = "---"`.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `breadcrumb(self, specs_root: Path, folder: Path, last: str) -> str`: one part per `README.md`, from `specs_root` down to `folder`. Each part is `"<icon> [<text>](<path>)"`, taken from the README's first `# <icon> <text>` line, with the path relative to `folder` (`"../../../README.md"` down to `"README.md"`). The parts and then `last` (`"📏 BR-F4-08 X"`) are joined with `" › "`. Raises `SESpecNavigationUnparsable`, naming the README, when one is missing or has no `# ` heading with an icon and a text.
   - `link(self, path: Path) -> str`: `"[<heading without its icon>](<file name>)"`, such as `"[BR-F4-07 Every use case has its flowchart](br-f4-07-every-use-case-has-its-flowchart.md)"`. Raises `SESpecNavigationUnparsable` when the page has no `# ` heading.
   - `footer(self, previous_link: Optional[str]) -> str`: `"⬅️ <previous_link> · ⬆️ [Up](README.md)"`, or `"⬆️ [Up](README.md)"` when `previous_link` is `None`.
   - `linked(self, text: str, path: Path, next_link: str) -> str`: the previous page's text, with `"➡️ <next_link>"` as the last part of its footer line, replacing a `➡️` part it already has. The footer line is the last non-empty line after the last `---` line, and holds `⬆️`. Raises `SESpecNavigationUnparsable`, naming `path` and the line, when there is no such footer.

3. `src/hscaffold/module/spec/page/navigation/contents.py`
   - `class SpecFolderContents`: the Contents table of a folder README.
   - ClassVars: `HEADING = "## Contents"`, `TABLE_HEADER = "| | ID | Page | Status |"`, `TABLE_RULE = "|---|---|---|---|"`, `STATUS = "⬜"`, `CELLS = 4`.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `ids(self, text: str, readme: Path) -> List[str]`: the IDs of the rows (their second cell), in order. Raises `SESpecContentsUnparsable`.
   - `added(self, text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`: the README text with the row `"| <icon> | <spec_id.text> | [<title>](<link>) | ⬜ |"` after the last row of the table of its `## Contents` section.
     - When the section has no table, a blank line, the header, the rule and the row are added at the end of the section, before the next `## ` heading or `---` line, or at the end of the text.
     - Raises `SESpecContentsUnparsable`, whose cause names `"<readme>:<line>"`, when there is no `## Contents` heading (line 1) or a row of the table does not have `CELLS` cells.

4. `src/hscaffold/module/spec/page/transaction.py`
   - `class SpecWriteTransaction`: writes a set of files, all or none.
   - ClassVars: `TEMPORARY_SUFFIX = ".hscaffold-tmp"`.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `write(self, texts: Mapping[Path, str]) -> None`: write every text as UTF-8 with its line endings unchanged, each first to a temporary sibling (`<name>.hscaffold-tmp`) and then moved with `os.replace`, in the order given.
     - When one write fails, the files already replaced get back their previous bytes, those that did not exist are removed, every temporary file is removed, and `SESpecPageUnwritable` is raised with the reason (the path and `type(error).__name__`).
     - It never creates a folder: a missing parent folder is a failure.

Exceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` from `hscaffold.exception.enums.ExitCode`:
- `SESpecContentsUnparsable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause names the README and the line to fix.
- `SESpecNavigationUnparsable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause names the file and the line.
- `SESpecPageUnwritable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause gives the reason.
- Existing ones: `SESpecTemplateSetUnreadable`, `SESpecTemplateNoSection`, `SESpecTemplateSectionRemoved`.

### <a id="k12"></a>K12: The page creation flow behind hscaffold spec new

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K09](#k09), [K10](#k10), [K11](#k11) | [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/page/creation.py`

**Done when:** `uv run pytest tests/module/spec -n 2`, `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass, and `uv run ruff check src/hscaffold/module/spec/page` passes.

**Brief:**

Write `SpecPageCreation`, the flow behind `hscaffold spec new` (ticket T3.06), exactly as pinned below, so that the tests of K05 in `tests/module/spec/page/creation/` pass. It puts together the classes of K09, K10 and K11.

Model it on `SpecFolder` of `src/hscaffold/module/spec/folder/folder.py`: the `LifecycleFlow` base, `_load_config`, the `modules.specs` check, and the refusal of a folder that is not below the project root (`SESpecFolderInvalid`).

What matters most:
- Every refusal (kind, owner, folder, request) comes before the lock is taken.
- The lock is released in a `finally`, whatever happens.
- All the texts of one page are computed before anything is written, and are written in one `SpecWriteTransaction`, the record last. A failure or an unparsable Contents therefore writes nothing and takes no ID.
- In a batch, each page is its own transaction under the one lock.

Specifications applied:
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`
- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`
- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`
- BR-F4-06, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md`
- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`
- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`
- REQ-T01-03, `docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md`
- The budgets `docs/specs/05-non-functional/reliability-and-repeatability.md` and `docs/specs/05-non-functional/platforms.md`: paths printed with `/`.

AGENT.md applies:
- the logger last and never passed to `super().__init__` or to the collaborators it creates;
- every function logs, and ERROR comes before each raise;
- `match`/`case` on `SpecOwnerKind`;
- no file content logged;
- Google docstrings.

Interface (the tests and the code meet on it): `src/hscaffold/module/spec/page/creation.py`

`class SpecPageCreation(LifecycleFlow)`: the flow behind `hscaffold spec new` (UC-F4-02).

The base is `hscaffold.module.lifecycle.lifecycle.LifecycleFlow`. It gives:
- `__init__(roots, scope=None, console=None, logger=None)`;
- `_load_config() -> HarnessConfig`, which raises `SELifecycleConfigRefused`;
- `CONFIG_FILE = "harness.yaml"`;
- `console: TerminalConsole`, with `write(text: str) -> None`.

ClassVars:
- `COMMAND = "spec new"`
- `DEFAULT_FOLDER = "docs/specs"`
- `MODULE_KEY = "modules.specs"`
- `README = "README.md"`
- `OWNER_PATTERN = r"^(F[1-9][0-9]*|T[0-9]{2})$"`

`__init__(self, roots: ScopeRoots, folder: Optional[str] = None, lock_timeout_s: Optional[float] = None, catalog: Optional[SpecKindCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`
- It calls `super().__init__(roots, AiToolScope.PROJECT, console)` and then sets its own logger.
- Attributes: `root` (`roots.project`), `folder: str` (`DEFAULT_FOLDER` when `None`), `lock_timeout_s` and `catalog` (a new `SpecKindCatalog()` when `None`).

`owner_folder(self, kind: SpecKind, owner: Optional[str]) -> Path`: the folder the page goes in.
- For a kind with an owner: `<root>/<folder>/<kind.section>/<f or t><owner number zero-padded to 2>-*/<kind.folder>`, the one folder matching the glob. `"F4"` gives `02-functional/f04-*/business-rules`, and `"T01"` gives `03-technical/t01-*/requirements`.
- For a kind whose owner is `SpecOwnerKind.NONE`: `<root>/<folder>/<kind.section>`.
- Raises `SESpecOwnerInvalid` when the owner is `None` for a kind that needs one, is given for a kind that takes none, does not match `OWNER_PATTERN`, or is `T` for a functional kind or `F` for a technical one.
- Raises `SESpecOwnerFolderMissing` when no folder or kind folder exists. Its cause names the folder expected, relative to the root with `/`, such as `"docs/specs/02-functional/f09-<name>/business-rules"`.
- Creates no folder.

`create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`: create the pages in order, and return the ID text and the path relative to the project root with `/` of each, such as `("BR-F4-08", "docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-<name>.md")`.
- Before anything is locked, it:
  - loads `harness.yaml` (`SELifecycleConfigRefused`);
  - refuses `modules.specs` false (`SESpecModuleOff`);
  - refuses a folder that is empty or absolute, or holds a `.` or `..` segment (`SESpecFolderInvalid`);
  - resolves every kind with `catalog.find` (`SESpecKindUnknown`) and every owner folder.
- Then, under one `IdAllocationLock(<root>/<folder>, lock_timeout_s)` released whatever happens, for each request in order:
  - `SpecIdAllocator().next_id(kind, owner, owner folder)`;
  - `PageFileName().file_name(id, title)`;
  - `PageTemplateSource(root, folder).text(kind, config)`, then `.page(text, f"# {kind.icon} {id.text} {title}", breadcrumb, footer)`;
  - the breadcrumb from `SpecPageNavigation().breadcrumb(<root>/<folder>, owner folder, f"{kind.icon} {id.text} {title}")`;
  - the previous page: the page directly in the owner folder of the same kind and owner with the highest number below the new one (read with `SpecIdAllocator.parse`). Its link (`SpecPageNavigation.link`) goes into the footer (`SpecPageNavigation.footer`), and its text gets the new page's link (`SpecPageNavigation.linked`);
  - the README row from `SpecFolderContents().added(readme text, readme, kind.icon, id, title, file name)` of `<owner folder>/README.md`;
  - the record text from `RetiredIdRecord().render(owner folder, id)`;
  - then one `SpecWriteTransaction().write` of the page, the previous page, the README and `ids.md`, the record last, so that a failure writes nothing and takes no ID.
- Also raises `SESpecIdLockTimeout`, `SESpecContentsUnparsable` (also for a missing folder README), `SESpecNavigationUnparsable`, `SESpecIdRecordUnreadable`, `SESpecPageUnwritable` (also when the page file already exists), `SESpecPageRequestInvalid`, and the template errors of `PageTemplateSource.text`.

`new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`:
- builds the requests: one `SpecPageRequest(kind=kind, owner=owner, title=title)`, or `PageBatchFile().read(<root>/<batch>)`;
- calls `create_all`;
- prints `"<ID> <path>"` per page with `console.write`;
- returns `ExitCode.SUCCESS`.
- Raises `SESpecPageRequestInvalid` (exit 2) when both a batch and a kind or title are given, when neither is given, when the kind has no title, or when the model refuses the request. Also raises the errors of `create_all`.

Collaborators, written by other tasks of this ticket:
- `hscaffold.module.spec.page.kind.catalog.SpecKindCatalog(folder=None)`, with `kinds()` and `find(code) -> SpecKind`. The kinds are uc, fl, br, e, s, req, i, d, q. br has the icon 📏, the section `02-functional`, the folder `business-rules` and digits 2. d has the icon 📜, the section `06-decisions`, no folder, owner none and digits 1.
- `hscaffold.module.spec.id.lock.IdAllocationLock(folder, timeout_s=None, poll_interval_s=None)`, with `acquire()`, `release()`, `holder()` and `FILE_NAME = ".ids.lock"`.
- `hscaffold.module.spec.id.record.RetiredIdRecord()`, with `read(folder)`, `render(folder, spec_id)` and `FILE_NAME = "ids.md"`.
- `hscaffold.module.spec.id.allocator.SpecIdAllocator()`, with `parse(text, kind, owner) -> Optional[SpecId]` and `next_id(kind, owner, folder) -> SpecId`.
- `hscaffold.module.spec.page.name.PageFileName()`, with `file_name(spec_id, title) -> str`.
- `hscaffold.module.spec.page.batch.PageBatchFile()`, with `read(path) -> List[SpecPageRequest]`.
- `hscaffold.module.spec.page.template.PageTemplateSource(root, folder)`, with `text(kind, config)` and `page(template_text, heading, breadcrumb, footer)`.
- `hscaffold.module.spec.page.navigation.link.SpecPageNavigation()`, with `breadcrumb`, `link`, `footer` and `linked`.
- `hscaffold.module.spec.page.navigation.contents.SpecFolderContents()`, with `ids` and `added`.
- `hscaffold.module.spec.page.transaction.SpecWriteTransaction()`, with `write(texts)`.
- The models `SpecKind`, `SpecOwnerKind`, `SpecId` and `SpecPageRequest` of `hscaffold.model.spec.{kind,id,page}`.

Exceptions, from `hscaffold.module.spec.exception`. Each takes `(cause, action)`, and `EXIT_CODE` is shown in brackets:
- `SESpecContentsUnparsable` (FAILURE)
- `SESpecIdLockTimeout` (FAILURE)
- `SESpecIdRecordUnreadable` (FAILURE)
- `SESpecKindCatalogUnreadable` (FAILURE)
- `SESpecKindUnknown` (USAGE)
- `SESpecNavigationUnparsable` (FAILURE)
- `SESpecOwnerFolderMissing` (USAGE)
- `SESpecOwnerInvalid` (USAGE)
- `SESpecPageRequestInvalid` (USAGE)
- `SESpecPageUnwritable` (FAILURE)
- the existing `SESpecModuleOff` and `SESpecFolderInvalid`.

### <a id="k13"></a>K13: The command class of hscaffold spec new, registered in the spec group

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K12](#k12) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/spec/new.py`
- `src/hscaffold/command/spec/spec.py`

**Done when:** `uv run pytest tests/command -n 2`, `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass, `uv run ruff check src/hscaffold/command/spec` passes, and `uv run hscaffold spec --help` lists `new`.

**Brief:**

Write `SpecNewCommand` in `src/hscaffold/command/spec/new.py` and register it in `SpecCommand.add_to` (`src/hscaffold/command/spec/spec.py`), exactly as pinned below, so that the tests of K06 in `tests/command/spec/` pass.

Copy the shape of `SpecInitCommand` in `src/hscaffold/command/spec/init.py`. The command class holds no logic (no branch, loop, `try`, `with` or comprehension) and calls the module.

Specifications applied:
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: the trigger, "Commands and configuration" and "Terminal screens".
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.
- The repository layout, `docs/specs/03-technical/repository-layout.md`.

The `AGENT.md` rules that apply here:
- Typer is imported only in `command/`;
- nothing reads `sys.argv`;
- the convention scanners `command-logic`, `command-line-library` and `sys-argv`;
- the logger last;
- Google docstrings, whose `Notes:` give the usage and the exit codes as in `SpecInitCommand`.

Interface (the tests and the code meet on it): `src/hscaffold/command/spec/new.py`

`class SpecNewCommand(LifecycleCommand)`: the command class of `hscaffold spec new`.
- The base is `hscaffold.command.lifecycle.LifecycleCommand`. It gives `NAME`, `HELP`, `_roots() -> ScopeRoots` (of `Path.cwd()` and `Path.home()`), `_leave(ctx: typer.Context, code: ExitCode) -> None`, the abstract `callback()` and `register(app: typer.Typer) -> None`.
- The class holds no logic: no branch, loop, `try`, `with` or comprehension.

ClassVars:
- `NAME = "new"`
- `HELP = "Create a specification page with its next free ID."`
- `KIND_HELP = "Kind of the page: uc, fl, br, e, s, req, i, d or q."`
- `OWNER_HELP = "Capability that owns the page, F<n> or T<nn>, none for d and q."`
- `TITLE_HELP = "Title of the page."`
- `BATCH_HELP = "JSON file with one object (kind, owner, title) per page."`
- `FOLDER_HELP = "Folder of the specifications, docs/specs when omitted."`

Methods:
- `__init__(self, logger: Optional[Logger] = None) -> None`: calls `super().__init__()` and then sets `self.logger = logger if logger else getLogger(__name__)`.
- `callback(self) -> Callable[..., None]`: returns `self.new`.
- `new(self, ctx: typer.Context, kind: Annotated[Optional[str], typer.Argument(help=SpecNewCommand.KIND_HELP)] = None, owner: Annotated[Optional[str], typer.Option("--owner", help=SpecNewCommand.OWNER_HELP)] = None, title: Annotated[Optional[str], typer.Option("--title", help=SpecNewCommand.TITLE_HELP)] = None, batch: Annotated[Optional[str], typer.Option("--batch", help=SpecNewCommand.BATCH_HELP)] = None, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecNewCommand.FOLDER_HELP)] = None) -> None`. Its body logs at debug, runs `code = SpecPageCreation(self._roots(), folder).new(kind, owner, title, batch)`, then `self._leave(ctx, code)`.

`src/hscaffold/command/spec/spec.py`: `SpecCommand.add_to` also runs `SpecNewCommand().register(group)`, after `SpecInitCommand`.

The command line:
- `hscaffold spec new <kind> --owner <owner> --title "<title>" [--batch <file.json>] [--folder <path>]` prints `"<ID> <path>"` per page, with `/` separators.
- Exit code 0 on success.
- Exit code 2 for an unknown kind (the cause lists the kinds), a malformed owner or an owner with no folder (the cause names the folder expected), a missing title, or a bad batch file.
- Exit code 1 for a failed write, an unparsable Contents or navigation, or a lock timeout.
- The exceptions reach `ErrorReport.guard` of `HscaffoldCommand`, which prints their cause and action and exits with their `EXIT_CODE`.

Built on `hscaffold.module.spec.page.creation.SpecPageCreation(roots: ScopeRoots, folder: Optional[str] = None, lock_timeout_s: Optional[float] = None, catalog=None, console=None, logger=None)`, with `.new(kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`.

### <a id="k14"></a>K14: READMEs of the spec module, the spec models and the command folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | none |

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

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` each print nothing.

**Brief:**

Update the three READMEs whose folders ticket T3.06 changes, and redraw their graphs, in the shape of the `readme` skill (`.claude/skills/readme/`) and TKT-29 (`docs/harness/rules/tkt-29.md`).

- `src/hscaffold/module/spec/README.md`: add page creation. Cover:
  - `page/creation.py`, the flow behind `spec new`;
  - the kind catalogue `page/kind/kinds.yaml`;
  - the file name and the batch file;
  - the template source and its override;
  - the breadcrumb, footer and Contents of `page/navigation/`;
  - the all-or-none write transaction;
  - `id/`: the `.ids.lock` lock, the `ids.md` record of given IDs and the allocator.
  Explain, in prose and in the Mermaid diagram, the order of UC-F4-02 (refuse, lock, allocate, build every text, write all or none, release, print), and why a failed run takes no ID.
- `src/hscaffold/model/spec/README.md`: add the models `SpecKind` with `SpecOwnerKind`, `SpecId` and `SpecPageRequest`, with their exceptions.
- `src/hscaffold/command/README.md`: add `hscaffold spec new <kind> --owner --title [--batch] [--folder]`, its output `<ID> <path>` and its exit codes.

Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Do not touch the container READMEs (`src/hscaffold/README.md`, `src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`): the run redraws them.

Link the specification pages by their IDs, as relative paths from each README:
- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`
- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`
- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`
- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`
- BR-F4-06, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md`
- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`
- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`
- D25, `docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md`

Write plain British English with no em dash. State only what the code and the specifications state.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the specification kind, ID and page request models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/spec/kind/test_kind.py",
      "tests/model/spec/kind/test_enums.py",
      "tests/model/spec/id/test_id.py",
      "tests/model/spec/page/test_request.py"
    ],
    "brief": "Write the tests, before the code, of the three new Pydantic models of ticket T3.06 and of the enum `SpecOwnerKind`, exactly on the interface pinned below.\n\nSpecifications applied:\n- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`. The ID text: kind, owner and number joined with dashes. The number has at least two digits, but decisions and questions are `D<n>` and `Q<n>`, unpadded.\n- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`.\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`. Its batch objects (kind, owner, title) become `SpecPageRequest`.\n- D25, `docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md`: one kind per template.\n- The repository layout, `docs/specs/03-technical/repository-layout.md`, and D37: models in `model/`.\n\nAGENT.md, \"Tests\":\n- one `Test<Model>` class per file, with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`;\n- `test_enums.py` with one `TestEnums` class;\n- no `__init__.py` in `tests/` and no `unittest.mock`;\n- assert the specific exception, such as `pytest.raises(SESpecIdInvalidNumber)`;\n- use `pytest.mark.parametrize` for the cases of one behaviour.\n\nWhat to cover:\n- `SpecId.text` gives `BR-F4-08` for `(BR, F4, 8)`, `D25` for `(D, None, 25, digits=1)` and `REQ-T01-03` for `(REQ, T01, 3)`. `slug` is the lower-cased text.\n- `SpecId` refuses a `bool` number, 0, a negative number, a lower-case prefix, an owner `F04` or `X1`, and digits out of `[1, 4]`.\n- The cross-field rule of `SpecKind` on owner and folder.\n- `SpecPageRequest` lower-cases the kind, upper-cases the owner, turns an empty owner into `None`, and refuses an empty title or one of several lines.\n- Round trip through `model_dump(by_alias=True)` and `model_validate`.\n\nInterface (the tests and the code meet on it): Package `hscaffold.model.spec`, with an `__init__.py` in each new folder.\n\nRules for every model (D37, AGENT.md \"Pydantic models\"):\n- `model` imports only `hscaffold.model` and `hscaffold.exception`, and never logs.\n- No `@classmethod`.\n- Validators are named `validate_<field>`, use `mode=\"before\"`, and raise the field's own exception with `(cause: str, action: str)`.\n- Every model has `ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True)`.\n- Strings are stripped and an empty one is refused. `None` becomes the default where there is one. A `bool` is refused where an `int` is expected.\n\n1. `src/hscaffold/model/spec/kind/enums.py`\n   - `@unique class SpecOwnerKind(StrEnum)`: `FUNCTIONAL = \"functional\"`, `NONE = \"none\"`, `TECHNICAL = \"technical\"`.\n\n2. `src/hscaffold/model/spec/kind/kind.py`\n   - `class SpecKind(BaseModel)`: one kind of page of the catalogue `kinds.yaml`.\n   - ClassVars:\n     - `CODE_PATTERN = r\"^[a-z]+$\"`\n     - `PREFIX_PATTERN = r\"^[A-Z]+$\"`\n     - `TEMPLATE_PATTERN = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"`\n     - `DIGITS_MIN = 1`\n     - `DIGITS_MAX = 4`\n   - Fields:\n     - `code: str`, such as `\"br\"`\n     - `prefix: str`, such as `\"BR\"`\n     - `template: str`: the template id of `templates.yaml`, such as `\"business-rule\"`\n     - `icon: str`: non-empty, such as `\"📏\"`\n     - `section: str`: a relative path below the specifications folder, with `/` separators, such as `\"02-functional\"`. It holds no `\\`, starts with no `/`, has no drive letter and no empty, `.` or `..` segment.\n     - `folder: Optional[str] = None`: one folder name matching `TEMPLATE_PATTERN` below the owner folder, such as `\"business-rules\"`. `None` when the pages sit in the section folder.\n     - `owner: SpecOwnerKind`\n     - `digits: int = 2`: the minimum width of the number, in `[DIGITS_MIN, DIGITS_MAX]`.\n   - `@model_validator(mode=\"after\")`: an owner `FUNCTIONAL` or `TECHNICAL` needs a folder, and `NONE` needs `folder` to be `None`. Otherwise it raises `SESpecKindInvalidFolder`.\n   - Exceptions, in `src/hscaffold/model/spec/kind/exception/spec_kind_exceptions.py`, re-exported by `exception/__init__.py` in a sorted `__all__`:\n     - `SEInvalidSpecKindException(SEInvalidModelException)` first;\n     - then, each a subclass of it: `SESpecKindInvalidCode`, `SESpecKindInvalidDigits`, `SESpecKindInvalidFolder`, `SESpecKindInvalidIcon`, `SESpecKindInvalidOwner`, `SESpecKindInvalidPrefix`, `SESpecKindInvalidSection`, `SESpecKindInvalidTemplate`.\n\n3. `src/hscaffold/model/spec/id/id.py`\n   - `class SpecId(BaseModel)`: one specification ID (E-F4-02).\n   - ClassVars:\n     - `PREFIX_PATTERN = r\"^[A-Z]+$\"`\n     - `OWNER_PATTERN = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"`\n     - `NUMBER_MIN = 1`\n     - `DIGITS_MIN = 1`\n     - `DIGITS_MAX = 4`\n   - Fields: `prefix: str`, `owner: Optional[str] = None`, `number: int` (at least `NUMBER_MIN`, `bool` refused), `digits: int = 2` (in `[DIGITS_MIN, DIGITS_MAX]`).\n   - Properties, under the public banner:\n     - `text -> str`: the prefix, the owner when there is one, and the number zero-padded to `digits`, joined with `-`. `SpecId(prefix=\"BR\", owner=\"F4\", number=8).text == \"BR-F4-08\"`, `SpecId(prefix=\"D\", number=25, digits=1).text == \"D25\"`, `SpecId(prefix=\"REQ\", owner=\"T01\", number=3).text == \"REQ-T01-03\"`.\n     - `slug -> str`: `text` lower-cased, such as `\"br-f4-08\"` or `\"d25\"`.\n   - Exceptions, in `src/hscaffold/model/spec/id/exception/spec_id_exceptions.py`, re-exported in a sorted `__all__`: `SEInvalidSpecIdException(SEInvalidModelException)` first, then `SESpecIdInvalidDigits`, `SESpecIdInvalidNumber`, `SESpecIdInvalidOwner`, `SESpecIdInvalidPrefix`.\n\n4. `src/hscaffold/model/spec/page/request.py`\n   - `class SpecPageRequest(BaseModel)`: one page to create, from the command line or one object of a batch file.\n   - Fields:\n     - `kind: str`: stripped, lower-cased, non-empty.\n     - `owner: Optional[str] = None`: stripped and upper-cased. An empty string becomes `None`.\n     - `title: str`: stripped, non-empty, one line. A value holding `\\n` or `\\r` is refused.\n   - Exceptions, in `src/hscaffold/model/spec/page/exception/spec_page_request_exceptions.py`, re-exported in a sorted `__all__`: `SEInvalidSpecPageRequestException(SEInvalidModelException)` first, then `SESpecPageRequestInvalidKind`, `SESpecPageRequestInvalidOwner`, `SESpecPageRequestInvalidTitle`.",
    "done_when": "The four files exist and `uv run ruff check tests/model/spec` passes. `uv run pytest tests/model/spec -n 2` fails only because `hscaffold.model.spec.kind`, `hscaffold.model.spec.id` and `hscaffold.model.spec.page` do not exist yet.",
    "interface": "Package `hscaffold.model.spec`, with an `__init__.py` in each new folder.\n\nRules for every model (D37, AGENT.md \"Pydantic models\"):\n- `model` imports only `hscaffold.model` and `hscaffold.exception`, and never logs.\n- No `@classmethod`.\n- Validators are named `validate_<field>`, use `mode=\"before\"`, and raise the field's own exception with `(cause: str, action: str)`.\n- Every model has `ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True)`.\n- Strings are stripped and an empty one is refused. `None` becomes the default where there is one. A `bool` is refused where an `int` is expected.\n\n1. `src/hscaffold/model/spec/kind/enums.py`\n   - `@unique class SpecOwnerKind(StrEnum)`: `FUNCTIONAL = \"functional\"`, `NONE = \"none\"`, `TECHNICAL = \"technical\"`.\n\n2. `src/hscaffold/model/spec/kind/kind.py`\n   - `class SpecKind(BaseModel)`: one kind of page of the catalogue `kinds.yaml`.\n   - ClassVars:\n     - `CODE_PATTERN = r\"^[a-z]+$\"`\n     - `PREFIX_PATTERN = r\"^[A-Z]+$\"`\n     - `TEMPLATE_PATTERN = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"`\n     - `DIGITS_MIN = 1`\n     - `DIGITS_MAX = 4`\n   - Fields:\n     - `code: str`, such as `\"br\"`\n     - `prefix: str`, such as `\"BR\"`\n     - `template: str`: the template id of `templates.yaml`, such as `\"business-rule\"`\n     - `icon: str`: non-empty, such as `\"📏\"`\n     - `section: str`: a relative path below the specifications folder, with `/` separators, such as `\"02-functional\"`. It holds no `\\`, starts with no `/`, has no drive letter and no empty, `.` or `..` segment.\n     - `folder: Optional[str] = None`: one folder name matching `TEMPLATE_PATTERN` below the owner folder, such as `\"business-rules\"`. `None` when the pages sit in the section folder.\n     - `owner: SpecOwnerKind`\n     - `digits: int = 2`: the minimum width of the number, in `[DIGITS_MIN, DIGITS_MAX]`.\n   - `@model_validator(mode=\"after\")`: an owner `FUNCTIONAL` or `TECHNICAL` needs a folder, and `NONE` needs `folder` to be `None`. Otherwise it raises `SESpecKindInvalidFolder`.\n   - Exceptions, in `src/hscaffold/model/spec/kind/exception/spec_kind_exceptions.py`, re-exported by `exception/__init__.py` in a sorted `__all__`:\n     - `SEInvalidSpecKindException(SEInvalidModelException)` first;\n     - then, each a subclass of it: `SESpecKindInvalidCode`, `SESpecKindInvalidDigits`, `SESpecKindInvalidFolder`, `SESpecKindInvalidIcon`, `SESpecKindInvalidOwner`, `SESpecKindInvalidPrefix`, `SESpecKindInvalidSection`, `SESpecKindInvalidTemplate`.\n\n3. `src/hscaffold/model/spec/id/id.py`\n   - `class SpecId(BaseModel)`: one specification ID (E-F4-02).\n   - ClassVars:\n     - `PREFIX_PATTERN = r\"^[A-Z]+$\"`\n     - `OWNER_PATTERN = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"`\n     - `NUMBER_MIN = 1`\n     - `DIGITS_MIN = 1`\n     - `DIGITS_MAX = 4`\n   - Fields: `prefix: str`, `owner: Optional[str] = None`, `number: int` (at least `NUMBER_MIN`, `bool` refused), `digits: int = 2` (in `[DIGITS_MIN, DIGITS_MAX]`).\n   - Properties, under the public banner:\n     - `text -> str`: the prefix, the owner when there is one, and the number zero-padded to `digits`, joined with `-`. `SpecId(prefix=\"BR\", owner=\"F4\", number=8).text == \"BR-F4-08\"`, `SpecId(prefix=\"D\", number=25, digits=1).text == \"D25\"`, `SpecId(prefix=\"REQ\", owner=\"T01\", number=3).text == \"REQ-T01-03\"`.\n     - `slug -> str`: `text` lower-cased, such as `\"br-f4-08\"` or `\"d25\"`.\n   - Exceptions, in `src/hscaffold/model/spec/id/exception/spec_id_exceptions.py`, re-exported in a sorted `__all__`: `SEInvalidSpecIdException(SEInvalidModelException)` first, then `SESpecIdInvalidDigits`, `SESpecIdInvalidNumber`, `SESpecIdInvalidOwner`, `SESpecIdInvalidPrefix`.\n\n4. `src/hscaffold/model/spec/page/request.py`\n   - `class SpecPageRequest(BaseModel)`: one page to create, from the command line or one object of a batch file.\n   - Fields:\n     - `kind: str`: stripped, lower-cased, non-empty.\n     - `owner: Optional[str] = None`: stripped and upper-cased. An empty string becomes `None`.\n     - `title: str`: stripped, non-empty, one line. A value holding `\\n` or `\\r` is refused.\n   - Exceptions, in `src/hscaffold/model/spec/page/exception/spec_page_request_exceptions.py`, re-exported in a sorted `__all__`: `SEInvalidSpecPageRequestException(SEInvalidModelException)` first, then `SESpecPageRequestInvalidKind`, `SESpecPageRequestInvalidOwner`, `SESpecPageRequestInvalidTitle`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the ID lock, the record of given IDs and the allocator",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/id/test_lock.py",
      "tests/module/spec/id/test_record.py",
      "tests/module/spec/id/test_allocator.py"
    ],
    "brief": "Write the tests, before the code, of the ID allocation of ticket T3.06, in `src/hscaffold/module/spec/id/`, on the interface pinned below.\n\nSpecifications applied:\n- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`: the highest number of the kind and owner plus one, never reallocated.\n- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`.\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: main flow steps 3 and 4, alternative flow 4a, error flow 3a, and the non-functional notes on the lock.\n- The reliability budget, `docs/specs/05-non-functional/reliability-and-repeatability.md`: safe when several agents run at once.\n\nWork in `tmp_path`. Build `SpecKind` values directly, for example `SpecKind(code=\"br\", prefix=\"BR\", template=\"business-rule\", icon=\"📏\", section=\"02-functional\", folder=\"business-rules\", owner=SpecOwnerKind.FUNCTIONAL)`, or a decision kind `(d, D, decision, 📜, 06-decisions, None, NONE, digits=1)`.\n\nCover:\n- Lock:\n  - acquire creates `.ids.lock` holding the holder text;\n  - a second lock with `timeout_s=0.2` raises `SESpecIdLockTimeout`, whose cause names the holder;\n  - release removes the file, and releasing twice is safe;\n  - release by a lock that does not hold it leaves the file;\n  - two threads that each acquire, append to a list and release never overlap.\n- Record:\n  - a missing file reads `[]`;\n  - `render` adds the header and `- BR-F4-08`, and writes nothing;\n  - the IDs read back in file order;\n  - a file that is not UTF-8 raises `SESpecIdRecordUnreadable`.\n- Allocator `parse`:\n  - `BR-F4-07` gives number 7;\n  - `br-f4-07-x.md` gives 7;\n  - `BR-F5-07` and `UC-F4-07` give `None` for kind br, owner F4;\n  - `d25-x.md` gives `D25`.\n- Allocator `next_id`:\n  - pages 01 to 07 give `BR-F4-08`;\n  - page 03 deleted still gives `BR-F4-08`;\n  - 09 in the record, with no page 09 on disk, gives 10;\n  - an ID written only in `README.md` counts;\n  - pages of another owner are ignored;\n  - a decision in a sub-folder (`06-decisions/product/d25-x.md`) counts for kind d;\n  - an empty folder gives `BR-F4-01`;\n  - `next_id` writes no file.\n\nTests follow AGENT.md \"Tests\": one `Test<Subject>` class per file, no `__init__.py` and no mocks.\n\nInterface (the tests and the code meet on it): Package `hscaffold.module.spec.id`, in `src/hscaffold/module/spec/id/__init__.py`.\n\nEvery class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.\n\nBuilt on:\n- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder: Optional[str]`, `owner: SpecOwnerKind` and `digits: int = 2`.\n- `hscaffold.model.spec.kind.enums.SpecOwnerKind`: `FUNCTIONAL`, `NONE`, `TECHNICAL`.\n- `hscaffold.model.spec.id.id.SpecId`, with the fields `prefix: str`, `owner: Optional[str] = None`, `number: int` and `digits: int = 2`, and the properties `text` (`\"BR-F4-08\"`, `\"D25\"`) and `slug` (`\"br-f4-08\"`).\n\n1. `src/hscaffold/module/spec/id/lock.py`\n   - `class IdAllocationLock`: the lock of the ID allocation of one specifications folder. It is a file created exclusively (`os.open` with `O_CREAT | O_EXCL | O_WRONLY`), safe across processes and threads.\n   - ClassVars: `FILE_NAME = \".ids.lock\"`, `TIMEOUT_S = 10.0`, `POLL_INTERVAL_S = 0.05`.\n   - `__init__(self, folder: Path, timeout_s: Optional[float] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None) -> None`. Attributes: `folder`, `path` (`folder / FILE_NAME`), `timeout_s` (defaults to `TIMEOUT_S`), `poll_interval_s` (defaults to `POLL_INTERVAL_S`), and `held: bool` (`False` until acquired).\n   - `holder(self) -> Optional[str]`: the text of the lock file, `\"pid <pid> on <host> since <UTC ISO time>\"`, or `None` when the lock is free.\n   - `acquire(self) -> None`: create the lock file with the holder text, retrying every `poll_interval_s` up to `timeout_s`. Raises `SESpecIdLockTimeout`, whose cause names the holder, when the lock is still held.\n   - `release(self) -> None`: remove the lock file when this instance holds it. Otherwise it does nothing. It is safe to call twice.\n\n2. `src/hscaffold/module/spec/id/record.py`\n   - `class RetiredIdRecord`: the record of every ID that `spec new` gave in a folder, kept beside the folder README, so that the ID of a deleted page is never reused (BR-F4-02).\n   - ClassVars: `FILE_NAME = \"ids.md\"`, and `HEADER: str`, the text written above the list: a `# ` heading line, a blank line, one sentence saying the file is written by `hscaffold spec new` and must not be edited, and a blank line.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `read(self, folder: Path) -> List[str]`: the ID texts listed in `folder / FILE_NAME`, one line `- <ID>` each, in file order. `[]` when the file does not exist. Raises `SESpecIdRecordUnreadable` when the file cannot be read or is not UTF-8.\n   - `render(self, folder: Path, spec_id: SpecId) -> str`: the text of the record with the line `- <spec_id.text>` appended, with `HEADER` first when the file does not exist yet. Writes nothing. Raises `SESpecIdRecordUnreadable`.\n\n3. `src/hscaffold/module/spec/id/allocator.py`\n   - `class SpecIdAllocator`: the next free ID of a kind and owner (E-F4-02, BR-F4-02).\n   - `__init__(self, record: Optional[RetiredIdRecord] = None, logger: Optional[Logger] = None) -> None`. `record` defaults to a new `RetiredIdRecord()`.\n   - `parse(self, text: str, kind: SpecKind, owner: Optional[str]) -> Optional[SpecId]`: the ID that starts `text`, read without regard to case, when it is of the kind and owner. `text` is an ID (`\"BR-F4-07\"`) or a file name (`\"br-f4-07-x.md\"`).\n     - The number must be followed by the end of the text or by a character that is not a letter or a digit.\n     - `\"BR-F4-07\"` for kind br and owner F5 gives `None`. `\"D25\"` and `\"d25-x.md\"` give `D25` for kind d with owner `None`.\n     - The `SpecId` returned has `digits=kind.digits`. Returns `None` when nothing matches.\n   - `next_id(self, kind: SpecKind, owner: Optional[str], folder: Path) -> SpecId`: the highest number of the kind and owner plus one, or 1 when there is none, read from:\n     - (a) the file names directly in `folder`, and in every sub-folder when `kind.owner` is `SpecOwnerKind.NONE`;\n     - (b) `RetiredIdRecord.read(folder)`;\n     - (c) every ID of the kind and owner written in `folder / \"README.md\"`, when it exists.\n     - It never returns a number those hold. It only reads, and takes no lock: the caller holds an `IdAllocationLock`. Raises `SESpecIdRecordUnreadable`.\n\nExceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family of `src/hscaffold/module/spec/exception/spec_errors.py`). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` ClassVar from `hscaffold.exception.enums.ExitCode`:\n- `SESpecIdLockTimeout(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`: the ID lock is still held after the timeout. The cause names the holder.\n- `SESpecIdRecordUnreadable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`: the record `ids.md` cannot be read.",
    "done_when": "The three files exist and `uv run ruff check tests/module/spec/id` passes. `uv run pytest tests/module/spec/id -n 2` fails only because `hscaffold.module.spec.id` and the new exceptions do not exist yet.",
    "interface": "Package `hscaffold.module.spec.id`, in `src/hscaffold/module/spec/id/__init__.py`.\n\nEvery class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.\n\nBuilt on:\n- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder: Optional[str]`, `owner: SpecOwnerKind` and `digits: int = 2`.\n- `hscaffold.model.spec.kind.enums.SpecOwnerKind`: `FUNCTIONAL`, `NONE`, `TECHNICAL`.\n- `hscaffold.model.spec.id.id.SpecId`, with the fields `prefix: str`, `owner: Optional[str] = None`, `number: int` and `digits: int = 2`, and the properties `text` (`\"BR-F4-08\"`, `\"D25\"`) and `slug` (`\"br-f4-08\"`).\n\n1. `src/hscaffold/module/spec/id/lock.py`\n   - `class IdAllocationLock`: the lock of the ID allocation of one specifications folder. It is a file created exclusively (`os.open` with `O_CREAT | O_EXCL | O_WRONLY`), safe across processes and threads.\n   - ClassVars: `FILE_NAME = \".ids.lock\"`, `TIMEOUT_S = 10.0`, `POLL_INTERVAL_S = 0.05`.\n   - `__init__(self, folder: Path, timeout_s: Optional[float] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None) -> None`. Attributes: `folder`, `path` (`folder / FILE_NAME`), `timeout_s` (defaults to `TIMEOUT_S`), `poll_interval_s` (defaults to `POLL_INTERVAL_S`), and `held: bool` (`False` until acquired).\n   - `holder(self) -> Optional[str]`: the text of the lock file, `\"pid <pid> on <host> since <UTC ISO time>\"`, or `None` when the lock is free.\n   - `acquire(self) -> None`: create the lock file with the holder text, retrying every `poll_interval_s` up to `timeout_s`. Raises `SESpecIdLockTimeout`, whose cause names the holder, when the lock is still held.\n   - `release(self) -> None`: remove the lock file when this instance holds it. Otherwise it does nothing. It is safe to call twice.\n\n2. `src/hscaffold/module/spec/id/record.py`\n   - `class RetiredIdRecord`: the record of every ID that `spec new` gave in a folder, kept beside the folder README, so that the ID of a deleted page is never reused (BR-F4-02).\n   - ClassVars: `FILE_NAME = \"ids.md\"`, and `HEADER: str`, the text written above the list: a `# ` heading line, a blank line, one sentence saying the file is written by `hscaffold spec new` and must not be edited, and a blank line.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `read(self, folder: Path) -> List[str]`: the ID texts listed in `folder / FILE_NAME`, one line `- <ID>` each, in file order. `[]` when the file does not exist. Raises `SESpecIdRecordUnreadable` when the file cannot be read or is not UTF-8.\n   - `render(self, folder: Path, spec_id: SpecId) -> str`: the text of the record with the line `- <spec_id.text>` appended, with `HEADER` first when the file does not exist yet. Writes nothing. Raises `SESpecIdRecordUnreadable`.\n\n3. `src/hscaffold/module/spec/id/allocator.py`\n   - `class SpecIdAllocator`: the next free ID of a kind and owner (E-F4-02, BR-F4-02).\n   - `__init__(self, record: Optional[RetiredIdRecord] = None, logger: Optional[Logger] = None) -> None`. `record` defaults to a new `RetiredIdRecord()`.\n   - `parse(self, text: str, kind: SpecKind, owner: Optional[str]) -> Optional[SpecId]`: the ID that starts `text`, read without regard to case, when it is of the kind and owner. `text` is an ID (`\"BR-F4-07\"`) or a file name (`\"br-f4-07-x.md\"`).\n     - The number must be followed by the end of the text or by a character that is not a letter or a digit.\n     - `\"BR-F4-07\"` for kind br and owner F5 gives `None`. `\"D25\"` and `\"d25-x.md\"` give `D25` for kind d with owner `None`.\n     - The `SpecId` returned has `digits=kind.digits`. Returns `None` when nothing matches.\n   - `next_id(self, kind: SpecKind, owner: Optional[str], folder: Path) -> SpecId`: the highest number of the kind and owner plus one, or 1 when there is none, read from:\n     - (a) the file names directly in `folder`, and in every sub-folder when `kind.owner` is `SpecOwnerKind.NONE`;\n     - (b) `RetiredIdRecord.read(folder)`;\n     - (c) every ID of the kind and owner written in `folder / \"README.md\"`, when it exists.\n     - It never returns a number those hold. It only reads, and takes no lock: the caller holds an `IdAllocationLock`. Raises `SESpecIdRecordUnreadable`.\n\nExceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family of `src/hscaffold/module/spec/exception/spec_errors.py`). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` ClassVar from `hscaffold.exception.enums.ExitCode`:\n- `SESpecIdLockTimeout(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`: the ID lock is still held after the timeout. The cause names the holder.\n- `SESpecIdRecordUnreadable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`: the record `ids.md` cannot be read.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the kind catalogue, the page file name and the batch file",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/page/kind/test_catalog.py",
      "tests/module/spec/page/test_name.py",
      "tests/module/spec/page/test_batch.py"
    ],
    "brief": "Write the tests, before the code, of the kind catalogue, the file name of a new page and the batch file of ticket T3.06, on the interface pinned below.\n\nSpecifications applied:\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: the kinds of the preconditions, main flow step 5 (`br-f4-08-copies-are-masked.md`), alternative flow 1a (batch), error flow 2b (unknown kind: list the kinds), and the non-functional notes (names valid on every system, at most 100 characters).\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.\n- D25, `docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md`: one kind per template.\n- The platforms budget, `docs/specs/05-non-functional/platforms.md`.\n\nCover:\n- Catalogue:\n  - the shipped `kinds.yaml` gives the nine kinds, in the order and with the values of the interface;\n  - every `template` names an entry of `SpecTemplateSet().entries()`;\n  - `find(\" BR \")` gives br;\n  - `find(\"nfr\")` raises `SESpecKindUnknown`, whose cause lists `uc, fl, br, e, s, req, i, d, q`;\n  - catalogues written to `tmp_path` that are missing, not YAML, without the `kinds` list, with a refused entry, or with a duplicate code or prefix raise `SESpecKindCatalogUnreadable`.\n- Name:\n  - the slugs of the examples;\n  - accents are folded: `\"Créer une page\"` gives `\"creer-une-page\"`;\n  - `file_name(BR-F4-08, \"Copies are masked\")` gives `\"br-f4-08-copies-are-masked.md\"`;\n  - a 300-character title gives a name of at most 100 characters that ends in `.md` and has no trailing `-` before it;\n  - a title of punctuation only raises `SESpecPageRequestInvalid`.\n- Batch:\n  - a list of three objects gives three requests in order;\n  - a missing file, invalid JSON, an object instead of a list, an empty list, or an object with an unknown key or an empty title raises `SESpecPageRequestInvalid`.\n\nTests follow AGENT.md \"Tests\": one `Test<Subject>` class per file, no `__init__.py` and no mocks.\n\nInterface (the tests and the code meet on it): Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.\n\nBuilt on:\n- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder: Optional[str] = None`, `owner: SpecOwnerKind` and `digits: int = 2`.\n- `hscaffold.model.spec.kind.enums.SpecOwnerKind`: `FUNCTIONAL = \"functional\"`, `NONE = \"none\"`, `TECHNICAL = \"technical\"`.\n- `hscaffold.model.spec.id.id.SpecId`, with the fields `prefix`, `owner: Optional[str] = None`, `number: int` and `digits: int = 2`, and the properties `text` (`\"BR-F4-08\"`) and `slug` (`\"br-f4-08\"`).\n- `hscaffold.model.spec.page.request.SpecPageRequest`, with the fields `kind: str`, `owner: Optional[str] = None` and `title: str`. It raises the `SEInvalidSpecPageRequestException` family.\n- `hscaffold.module.spec.template.set.SpecTemplateSet().entries()`.\n\n1. `src/hscaffold/module/spec/page/kind/catalog.py`, with its data `src/hscaffold/module/spec/page/kind/kinds.yaml`\n   - `class SpecKindCatalog`: the catalogue of the kinds of page, read from `kinds.yaml`.\n   - ClassVars: `CATALOG_FILE = \"kinds.yaml\"`, `LIST_KEY = \"kinds\"`.\n   - `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `folder` defaults to the folder of `catalog.py`.\n   - `kinds(self) -> List[SpecKind]`: the entries in file order. Raises `SESpecKindCatalogUnreadable` when the file is missing, cannot be read, is not YAML, is not a mapping with a list under `kinds`, holds an entry `SpecKind` refuses, or holds two entries that share a code or a prefix.\n   - `find(self, code: str) -> SpecKind`: the kind whose code is `code`, stripped and lower-cased. Raises `SESpecKindUnknown`, whose cause lists every code of the catalogue in file order, joined with `\", \"`: `uc, fl, br, e, s, req, i, d, q`. Also raises `SESpecKindCatalogUnreadable`.\n   - `kinds.yaml` holds a list under `kinds`. Each entry has the keys `code`, `prefix`, `template`, `icon`, `section`, `folder`, `owner` and `digits`, in this order:\n\n     | code | prefix | template | icon | section | folder | owner | digits |\n     | --- | --- | --- | --- | --- | --- | --- | --- |\n     | uc | UC | use-case | 📝 | 02-functional | use-cases | functional | 2 |\n     | fl | FL | flow | 🔀 | 02-functional | flows | functional | 2 |\n     | br | BR | business-rule | 📏 | 02-functional | business-rules | functional | 2 |\n     | e | E | entity | 🗃️ | 02-functional | data | functional | 2 |\n     | s | S | screen | 🖥️ | 02-functional | screens | functional | 2 |\n     | req | REQ | requirement | 📌 | 03-technical | requirements | technical | 2 |\n     | i | I | interface | 🔌 | 03-technical | interfaces | technical | 2 |\n     | d | D | decision | 📜 | 06-decisions | null | none | 1 |\n     | q | Q | question | ❓ | 07-questions | null | none | 1 |\n\n2. `src/hscaffold/module/spec/page/name.py`\n   - `class PageFileName`: the file name of a new page, valid on Windows, macOS and Linux.\n   - ClassVars: `SUFFIX = \".md\"`, `NAME_CHARS_MAX = 100`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `slug(self, title: str) -> str`: the title folded to ASCII (`unicodedata` NFKD, with what is not ASCII dropped) and lower-cased. Every run of characters outside `[a-z0-9]` becomes one `-`, and `-` is stripped at both ends. `\"Copies are masked\"` gives `\"copies-are-masked\"`, and `\"A page keeps its template's sections\"` gives `\"a-page-keeps-its-template-s-sections\"`.\n   - `file_name(self, spec_id: SpecId, title: str) -> str`: `\"<spec_id.slug>-<slug(title)>.md\"`. When it is longer than `NAME_CHARS_MAX` characters with its suffix, the slug is cut at its last `-` that keeps it within the limit (a hard cut when there is none). `SpecId BR-F4-08` with `\"Copies are masked\"` gives `\"br-f4-08-copies-are-masked.md\"`. Raises `SESpecPageRequestInvalid` when `slug(title)` is empty.\n\n3. `src/hscaffold/module/spec/page/batch.py`\n   - `class PageBatchFile`: the batch file of `--batch`, a JSON list with one object per page.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `read(self, path: Path) -> List[SpecPageRequest]`: the requests in file order. Each object `{\"kind\", \"owner\", \"title\"}` is validated by `SpecPageRequest.model_validate`. Raises `SESpecPageRequestInvalid` when the file is missing, cannot be read, is not UTF-8, is not JSON or is not a non-empty list, or when an object is refused. The cause then names the object's index.\n\nExceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` from `hscaffold.exception.enums.ExitCode`:\n- `SESpecKindCatalogUnreadable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`.\n- `SESpecKindUnknown(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`. The cause lists every known kind code.\n- `SESpecPageRequestInvalid(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`.",
    "done_when": "The three files exist and `uv run ruff check tests/module/spec/page` passes. `uv run pytest tests/module/spec/page/kind tests/module/spec/page/test_name.py tests/module/spec/page/test_batch.py -n 2` fails only because the modules and exceptions pinned do not exist yet.",
    "interface": "Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.\n\nBuilt on:\n- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder: Optional[str] = None`, `owner: SpecOwnerKind` and `digits: int = 2`.\n- `hscaffold.model.spec.kind.enums.SpecOwnerKind`: `FUNCTIONAL = \"functional\"`, `NONE = \"none\"`, `TECHNICAL = \"technical\"`.\n- `hscaffold.model.spec.id.id.SpecId`, with the fields `prefix`, `owner: Optional[str] = None`, `number: int` and `digits: int = 2`, and the properties `text` (`\"BR-F4-08\"`) and `slug` (`\"br-f4-08\"`).\n- `hscaffold.model.spec.page.request.SpecPageRequest`, with the fields `kind: str`, `owner: Optional[str] = None` and `title: str`. It raises the `SEInvalidSpecPageRequestException` family.\n- `hscaffold.module.spec.template.set.SpecTemplateSet().entries()`.\n\n1. `src/hscaffold/module/spec/page/kind/catalog.py`, with its data `src/hscaffold/module/spec/page/kind/kinds.yaml`\n   - `class SpecKindCatalog`: the catalogue of the kinds of page, read from `kinds.yaml`.\n   - ClassVars: `CATALOG_FILE = \"kinds.yaml\"`, `LIST_KEY = \"kinds\"`.\n   - `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `folder` defaults to the folder of `catalog.py`.\n   - `kinds(self) -> List[SpecKind]`: the entries in file order. Raises `SESpecKindCatalogUnreadable` when the file is missing, cannot be read, is not YAML, is not a mapping with a list under `kinds`, holds an entry `SpecKind` refuses, or holds two entries that share a code or a prefix.\n   - `find(self, code: str) -> SpecKind`: the kind whose code is `code`, stripped and lower-cased. Raises `SESpecKindUnknown`, whose cause lists every code of the catalogue in file order, joined with `\", \"`: `uc, fl, br, e, s, req, i, d, q`. Also raises `SESpecKindCatalogUnreadable`.\n   - `kinds.yaml` holds a list under `kinds`. Each entry has the keys `code`, `prefix`, `template`, `icon`, `section`, `folder`, `owner` and `digits`, in this order:\n\n     | code | prefix | template | icon | section | folder | owner | digits |\n     | --- | --- | --- | --- | --- | --- | --- | --- |\n     | uc | UC | use-case | 📝 | 02-functional | use-cases | functional | 2 |\n     | fl | FL | flow | 🔀 | 02-functional | flows | functional | 2 |\n     | br | BR | business-rule | 📏 | 02-functional | business-rules | functional | 2 |\n     | e | E | entity | 🗃️ | 02-functional | data | functional | 2 |\n     | s | S | screen | 🖥️ | 02-functional | screens | functional | 2 |\n     | req | REQ | requirement | 📌 | 03-technical | requirements | technical | 2 |\n     | i | I | interface | 🔌 | 03-technical | interfaces | technical | 2 |\n     | d | D | decision | 📜 | 06-decisions | null | none | 1 |\n     | q | Q | question | ❓ | 07-questions | null | none | 1 |\n\n2. `src/hscaffold/module/spec/page/name.py`\n   - `class PageFileName`: the file name of a new page, valid on Windows, macOS and Linux.\n   - ClassVars: `SUFFIX = \".md\"`, `NAME_CHARS_MAX = 100`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `slug(self, title: str) -> str`: the title folded to ASCII (`unicodedata` NFKD, with what is not ASCII dropped) and lower-cased. Every run of characters outside `[a-z0-9]` becomes one `-`, and `-` is stripped at both ends. `\"Copies are masked\"` gives `\"copies-are-masked\"`, and `\"A page keeps its template's sections\"` gives `\"a-page-keeps-its-template-s-sections\"`.\n   - `file_name(self, spec_id: SpecId, title: str) -> str`: `\"<spec_id.slug>-<slug(title)>.md\"`. When it is longer than `NAME_CHARS_MAX` characters with its suffix, the slug is cut at its last `-` that keeps it within the limit (a hard cut when there is none). `SpecId BR-F4-08` with `\"Copies are masked\"` gives `\"br-f4-08-copies-are-masked.md\"`. Raises `SESpecPageRequestInvalid` when `slug(title)` is empty.\n\n3. `src/hscaffold/module/spec/page/batch.py`\n   - `class PageBatchFile`: the batch file of `--batch`, a JSON list with one object per page.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `read(self, path: Path) -> List[SpecPageRequest]`: the requests in file order. Each object `{\"kind\", \"owner\", \"title\"}` is validated by `SpecPageRequest.model_validate`. Raises `SESpecPageRequestInvalid` when the file is missing, cannot be read, is not UTF-8, is not JSON or is not a non-empty list, or when an object is refused. The cause then names the object's index.\n\nExceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` from `hscaffold.exception.enums.ExitCode`:\n- `SESpecKindCatalogUnreadable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`.\n- `SESpecKindUnknown(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`. The cause lists every known kind code.\n- `SESpecPageRequestInvalid(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the page template, the navigation, the Contents and the write transaction",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/page/test_template.py",
      "tests/module/spec/page/test_transaction.py",
      "tests/module/spec/page/navigation/test_link.py",
      "tests/module/spec/page/navigation/test_contents.py"
    ],
    "brief": "Write the tests, before the code, of how a new page's text, its navigation and its Contents row are built and written all or none (ticket T3.06), on the interface pinned below.\n\nSpecifications applied:\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: main flow steps 2, 6 and 7, error flows 6b and 7a, and the postconditions.\n- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`: the breadcrumb, sections, footer, Contents row and status `⬜` to specify.\n- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`.\n- BR-F4-06, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md`.\n- REQ-T01-03, `docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md`.\n\nFormats to copy are in this repository: the breadcrumb and footer of any page of `docs/specs/02-functional/f04-specifications/business-rules/`, and the Contents table of its `README.md`.\n\nCover:\n- Template:\n  - `text` of the br kind holds the shipped business-rule sections in order;\n  - an override file at `<tmp>/.hscaffold/overrides/docs/specs/_templates/business-rule.md` replaces it, as `tests/module/spec/folder/test_render.py` writes overrides;\n  - a use-case override without `## Flowchart` raises `SESpecTemplateSectionRemoved`;\n  - an override with no section raises `SESpecTemplateNoSection`;\n  - `page` gives the breadcrumb first, then the heading and `**Status:** ⬜ to specify`, the template's `## ` sections in order, its own status line gone, then `---` and the footer last.\n  - Build `HarnessConfig` from a valid `harness.yaml` mapping, as `tests/module/spec/folder/test_render.py` does.\n- Link:\n  - the breadcrumb of a tree with root, section, capability and kind READMEs gives `🏠 [..](../../../README.md) › ... › 📏 [Business rules](README.md) › 📏 BR-F4-08 X`;\n  - a README with no heading raises `SESpecNavigationUnparsable` naming it;\n  - `link` of a page;\n  - `footer` with and without a previous page;\n  - `linked` adds `➡️` to a footer that has none, and replaces an existing `➡️`;\n  - a page with no footer raises `SESpecNavigationUnparsable`.\n- Contents:\n  - `ids` of the table;\n  - `added` appends the row after the last row;\n  - a section without a table gets the header, the rule and the row;\n  - no `## Contents` raises `SESpecContentsUnparsable` naming line 1;\n  - a row with three cells raises it naming that row's line.\n- Transaction:\n  - three files written, two new and one replaced;\n  - when one target fails (its path is an existing directory), every file is back to its bytes, the new ones are absent, no temporary file is left, and `SESpecPageUnwritable` is raised;\n  - a missing parent folder fails and creates no folder.\n\nTests follow AGENT.md \"Tests\": one `Test<Subject>` class per file, no `__init__.py` and no mocks.\n\nInterface (the tests and the code meet on it): Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.\n\nBuilt on:\n- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder`, `owner` and `digits`.\n- `hscaffold.model.spec.id.id.SpecId`, with the properties `text` and `slug`.\n- `hscaffold.module.spec.template.set.SpecTemplateSet`, with `entries()` and `templates()`.\n- `hscaffold.module.spec.template.section.check.TemplateSectionCheck`, with `check(template: SpecTemplate, text: str, source: str) -> None`.\n- `hscaffold.managed.template.template.TemplateRenderer(templates)`, with `.render(template_id, config).text`.\n- `hscaffold.managed.override.folder.OverrideFolder(root)`, with `.merge_all(rendered: Mapping[str, str]) -> OverrideReport` (fields `merged`, `applied`) and `DEFAULT_FOLDER = \".hscaffold/overrides\"`.\n- `hscaffold.model.config.harness.config.config.HarnessConfig`.\n\n1. `src/hscaffold/module/spec/page/template.py`\n   - `class PageTemplateSource`: the template of a kind (the project's override if there is one, else the shipped one, BR-F4-06), and the text of a new page built from it.\n   - ClassVars: `TEMPLATES_FOLDER = \"_templates\"`, `STATUS_PREFIX = \"**Status:**\"`, `STATUS = \"⬜ to specify\"`.\n   - `__init__(self, root: Path, folder: str, template_set: Optional[SpecTemplateSet] = None, section_check: Optional[TemplateSectionCheck] = None, logger: Optional[Logger] = None) -> None`. `root` is the project root. `folder` is the specifications folder relative to it, with `/` separators (`\"docs/specs\"`).\n   - `text(self, kind: SpecKind, config: HarnessConfig) -> str`:\n     - the shipped template whose id is `kind.template`, rendered with `TemplateRenderer(template_set.templates()).render(id, config).text`;\n     - merged through `OverrideFolder(root).merge_all({f\"{folder}/_templates/{id}.md\": text})`, so that an override file at `.hscaffold/overrides/<folder>/_templates/<id>.md` replaces the shipped text;\n     - an override that applies is checked with `section_check.check(entry, merged text, f\".hscaffold/overrides/{folder}/_templates/{id}.md\")`.\n     - Raises `SESpecTemplateSetUnreadable` (also when no entry has the id), `SETemplateNotFound`, `SETemplateVariableMissing`, `SETemplateVariableInvalid`, `SESpecTemplateNoSection` and `SESpecTemplateSectionRemoved`.\n   - `page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`: the new page, made of, in order:\n     - the breadcrumb line;\n     - a blank line;\n     - the heading line (`\"# 📏 BR-F4-08 X\"`);\n     - a blank line;\n     - `\"**Status:** ⬜ to specify\"`;\n     - the template below its first `# ` line, unchanged but for its own `**Status:**` line, which is removed (every `## ` section is kept, in order);\n     - a blank line, `\"---\"`, a blank line, then the footer line and a final newline.\n\n2. `src/hscaffold/module/spec/page/navigation/link.py`\n   - `class SpecPageNavigation`: the breadcrumb, the footer and the next link of the previous page (E-F4-01).\n   - ClassVars: `SEPARATOR = \" › \"`, `FOOTER_SEPARATOR = \" · \"`, `PREVIOUS = \"⬅️\"`, `UP = \"⬆️ [Up](README.md)\"`, `NEXT = \"➡️\"`, `RULE = \"---\"`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `breadcrumb(self, specs_root: Path, folder: Path, last: str) -> str`: one part per `README.md`, from `specs_root` down to `folder`. Each part is `\"<icon> [<text>](<path>)\"`, taken from the README's first `# <icon> <text>` line, with the path relative to `folder` (`\"../../../README.md\"` down to `\"README.md\"`). The parts and then `last` (`\"📏 BR-F4-08 X\"`) are joined with `\" › \"`. Raises `SESpecNavigationUnparsable`, naming the README, when one is missing or has no `# ` heading with an icon and a text.\n   - `link(self, path: Path) -> str`: `\"[<heading without its icon>](<file name>)\"`, such as `\"[BR-F4-07 Every use case has its flowchart](br-f4-07-every-use-case-has-its-flowchart.md)\"`. Raises `SESpecNavigationUnparsable` when the page has no `# ` heading.\n   - `footer(self, previous_link: Optional[str]) -> str`: `\"⬅️ <previous_link> · ⬆️ [Up](README.md)\"`, or `\"⬆️ [Up](README.md)\"` when `previous_link` is `None`.\n   - `linked(self, text: str, path: Path, next_link: str) -> str`: the previous page's text, with `\"➡️ <next_link>\"` as the last part of its footer line, replacing a `➡️` part it already has. The footer line is the last non-empty line after the last `---` line, and holds `⬆️`. Raises `SESpecNavigationUnparsable`, naming `path` and the line, when there is no such footer.\n\n3. `src/hscaffold/module/spec/page/navigation/contents.py`\n   - `class SpecFolderContents`: the Contents table of a folder README.\n   - ClassVars: `HEADING = \"## Contents\"`, `TABLE_HEADER = \"| | ID | Page | Status |\"`, `TABLE_RULE = \"|---|---|---|---|\"`, `STATUS = \"⬜\"`, `CELLS = 4`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `ids(self, text: str, readme: Path) -> List[str]`: the IDs of the rows (their second cell), in order. Raises `SESpecContentsUnparsable`.\n   - `added(self, text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`: the README text with the row `\"| <icon> | <spec_id.text> | [<title>](<link>) | ⬜ |\"` after the last row of the table of its `## Contents` section.\n     - When the section has no table, a blank line, the header, the rule and the row are added at the end of the section, before the next `## ` heading or `---` line, or at the end of the text.\n     - Raises `SESpecContentsUnparsable`, whose cause names `\"<readme>:<line>\"`, when there is no `## Contents` heading (line 1) or a row of the table does not have `CELLS` cells.\n\n4. `src/hscaffold/module/spec/page/transaction.py`\n   - `class SpecWriteTransaction`: writes a set of files, all or none.\n   - ClassVars: `TEMPORARY_SUFFIX = \".hscaffold-tmp\"`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `write(self, texts: Mapping[Path, str]) -> None`: write every text as UTF-8 with its line endings unchanged, each first to a temporary sibling (`<name>.hscaffold-tmp`) and then moved with `os.replace`, in the order given.\n     - When one write fails, the files already replaced get back their previous bytes, those that did not exist are removed, every temporary file is removed, and `SESpecPageUnwritable` is raised with the reason (the path and `type(error).__name__`).\n     - It never creates a folder: a missing parent folder is a failure.\n\nExceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` from `hscaffold.exception.enums.ExitCode`:\n- `SESpecContentsUnparsable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause names the README and the line to fix.\n- `SESpecNavigationUnparsable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause names the file and the line.\n- `SESpecPageUnwritable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause gives the reason.\n- Existing ones: `SESpecTemplateSetUnreadable`, `SESpecTemplateNoSection`, `SESpecTemplateSectionRemoved`.",
    "done_when": "The four files exist and `uv run ruff check tests/module/spec/page` passes. `uv run pytest tests/module/spec/page/test_template.py tests/module/spec/page/test_transaction.py tests/module/spec/page/navigation -n 2` fails only because the modules and exceptions pinned do not exist yet.",
    "interface": "Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.\n\nBuilt on:\n- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder`, `owner` and `digits`.\n- `hscaffold.model.spec.id.id.SpecId`, with the properties `text` and `slug`.\n- `hscaffold.module.spec.template.set.SpecTemplateSet`, with `entries()` and `templates()`.\n- `hscaffold.module.spec.template.section.check.TemplateSectionCheck`, with `check(template: SpecTemplate, text: str, source: str) -> None`.\n- `hscaffold.managed.template.template.TemplateRenderer(templates)`, with `.render(template_id, config).text`.\n- `hscaffold.managed.override.folder.OverrideFolder(root)`, with `.merge_all(rendered: Mapping[str, str]) -> OverrideReport` (fields `merged`, `applied`) and `DEFAULT_FOLDER = \".hscaffold/overrides\"`.\n- `hscaffold.model.config.harness.config.config.HarnessConfig`.\n\n1. `src/hscaffold/module/spec/page/template.py`\n   - `class PageTemplateSource`: the template of a kind (the project's override if there is one, else the shipped one, BR-F4-06), and the text of a new page built from it.\n   - ClassVars: `TEMPLATES_FOLDER = \"_templates\"`, `STATUS_PREFIX = \"**Status:**\"`, `STATUS = \"⬜ to specify\"`.\n   - `__init__(self, root: Path, folder: str, template_set: Optional[SpecTemplateSet] = None, section_check: Optional[TemplateSectionCheck] = None, logger: Optional[Logger] = None) -> None`. `root` is the project root. `folder` is the specifications folder relative to it, with `/` separators (`\"docs/specs\"`).\n   - `text(self, kind: SpecKind, config: HarnessConfig) -> str`:\n     - the shipped template whose id is `kind.template`, rendered with `TemplateRenderer(template_set.templates()).render(id, config).text`;\n     - merged through `OverrideFolder(root).merge_all({f\"{folder}/_templates/{id}.md\": text})`, so that an override file at `.hscaffold/overrides/<folder>/_templates/<id>.md` replaces the shipped text;\n     - an override that applies is checked with `section_check.check(entry, merged text, f\".hscaffold/overrides/{folder}/_templates/{id}.md\")`.\n     - Raises `SESpecTemplateSetUnreadable` (also when no entry has the id), `SETemplateNotFound`, `SETemplateVariableMissing`, `SETemplateVariableInvalid`, `SESpecTemplateNoSection` and `SESpecTemplateSectionRemoved`.\n   - `page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`: the new page, made of, in order:\n     - the breadcrumb line;\n     - a blank line;\n     - the heading line (`\"# 📏 BR-F4-08 X\"`);\n     - a blank line;\n     - `\"**Status:** ⬜ to specify\"`;\n     - the template below its first `# ` line, unchanged but for its own `**Status:**` line, which is removed (every `## ` section is kept, in order);\n     - a blank line, `\"---\"`, a blank line, then the footer line and a final newline.\n\n2. `src/hscaffold/module/spec/page/navigation/link.py`\n   - `class SpecPageNavigation`: the breadcrumb, the footer and the next link of the previous page (E-F4-01).\n   - ClassVars: `SEPARATOR = \" › \"`, `FOOTER_SEPARATOR = \" · \"`, `PREVIOUS = \"⬅️\"`, `UP = \"⬆️ [Up](README.md)\"`, `NEXT = \"➡️\"`, `RULE = \"---\"`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `breadcrumb(self, specs_root: Path, folder: Path, last: str) -> str`: one part per `README.md`, from `specs_root` down to `folder`. Each part is `\"<icon> [<text>](<path>)\"`, taken from the README's first `# <icon> <text>` line, with the path relative to `folder` (`\"../../../README.md\"` down to `\"README.md\"`). The parts and then `last` (`\"📏 BR-F4-08 X\"`) are joined with `\" › \"`. Raises `SESpecNavigationUnparsable`, naming the README, when one is missing or has no `# ` heading with an icon and a text.\n   - `link(self, path: Path) -> str`: `\"[<heading without its icon>](<file name>)\"`, such as `\"[BR-F4-07 Every use case has its flowchart](br-f4-07-every-use-case-has-its-flowchart.md)\"`. Raises `SESpecNavigationUnparsable` when the page has no `# ` heading.\n   - `footer(self, previous_link: Optional[str]) -> str`: `\"⬅️ <previous_link> · ⬆️ [Up](README.md)\"`, or `\"⬆️ [Up](README.md)\"` when `previous_link` is `None`.\n   - `linked(self, text: str, path: Path, next_link: str) -> str`: the previous page's text, with `\"➡️ <next_link>\"` as the last part of its footer line, replacing a `➡️` part it already has. The footer line is the last non-empty line after the last `---` line, and holds `⬆️`. Raises `SESpecNavigationUnparsable`, naming `path` and the line, when there is no such footer.\n\n3. `src/hscaffold/module/spec/page/navigation/contents.py`\n   - `class SpecFolderContents`: the Contents table of a folder README.\n   - ClassVars: `HEADING = \"## Contents\"`, `TABLE_HEADER = \"| | ID | Page | Status |\"`, `TABLE_RULE = \"|---|---|---|---|\"`, `STATUS = \"⬜\"`, `CELLS = 4`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `ids(self, text: str, readme: Path) -> List[str]`: the IDs of the rows (their second cell), in order. Raises `SESpecContentsUnparsable`.\n   - `added(self, text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`: the README text with the row `\"| <icon> | <spec_id.text> | [<title>](<link>) | ⬜ |\"` after the last row of the table of its `## Contents` section.\n     - When the section has no table, a blank line, the header, the rule and the row are added at the end of the section, before the next `## ` heading or `---` line, or at the end of the text.\n     - Raises `SESpecContentsUnparsable`, whose cause names `\"<readme>:<line>\"`, when there is no `## Contents` heading (line 1) or a row of the table does not have `CELLS` cells.\n\n4. `src/hscaffold/module/spec/page/transaction.py`\n   - `class SpecWriteTransaction`: writes a set of files, all or none.\n   - ClassVars: `TEMPORARY_SUFFIX = \".hscaffold-tmp\"`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `write(self, texts: Mapping[Path, str]) -> None`: write every text as UTF-8 with its line endings unchanged, each first to a temporary sibling (`<name>.hscaffold-tmp`) and then moved with `os.replace`, in the order given.\n     - When one write fails, the files already replaced get back their previous bytes, those that did not exist are removed, every temporary file is removed, and `SESpecPageUnwritable` is raised with the reason (the path and `type(error).__name__`).\n     - It never creates a folder: a missing parent folder is a failure.\n\nExceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` from `hscaffold.exception.enums.ExitCode`:\n- `SESpecContentsUnparsable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause names the README and the line to fix.\n- `SESpecNavigationUnparsable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause names the file and the line.\n- `SESpecPageUnwritable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause gives the reason.\n- Existing ones: `SESpecTemplateSetUnreadable`, `SESpecTemplateNoSection`, `SESpecTemplateSectionRemoved`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the page creation flow, one per acceptance criterion",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/page/creation/helpers.py",
      "tests/module/spec/page/creation/test_create.py",
      "tests/module/spec/page/creation/test_refusal.py",
      "tests/module/spec/page/creation/test_concurrency.py"
    ],
    "brief": "Write the tests, before the code, of `SpecPageCreation`, the flow behind `hscaffold spec new` (ticket T3.06). They cover the acceptance criteria of `docs/tickets/T3.06/TICKET.md` on the interface pinned below.\n\nSpecifications applied:\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`\n- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`\n- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`\n- BR-F4-06, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md`\n- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`\n- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`\n- REQ-T01-03, `docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md`\n- The budgets `docs/specs/05-non-functional/reliability-and-repeatability.md` and `docs/specs/05-non-functional/platforms.md`.\n\n`helpers.py` holds the shared builders, imported by their full path (`from tests.module.spec.page.creation.helpers import ...`):\n- a project in `tmp_path` with a valid `harness.yaml` (`modules.specs` true, as `tests/command/spec/test_init.py` writes it);\n- `docs/specs/README.md` (`# 🏠 Demo specifications`), `02-functional/README.md` (`# 🧩 Functional capabilities`) and `02-functional/f04-specifications/README.md` (`# 📚 F4 Specifications`);\n- `business-rules/README.md` with a Contents table of `BR-F4-01` to `BR-F4-07`, and the seven pages, each with a heading, a `---` and a footer;\n- `06-decisions/README.md` with a `## Contents` section and no table;\n- a snapshot of every file's bytes.\n\n`test_create.py` (`TestCreate`):\n- criterion 1: the new page is `BR-F4-08` and its name starts `br-f4-08-`;\n- criterion 2: with `br-f4-03-*.md` deleted the ID is `BR-F4-08`; with page 08 created then deleted along with its Contents row, the next ID is `BR-F4-09`, because `ids.md` remembers 08;\n- criterion 3: the page holds the template's sections in order, `**Status:** ⬜ to specify`, the breadcrumb and the footer `⬅️ [BR-F4-07 ...](br-f4-07-....md) · ⬆️ [Up](README.md)`; page 07 now links `➡️` to it; the README row `| 📏 | BR-F4-08 | [X](br-f4-08-<name>.md) | ⬜ |` is last;\n- criterion 7: an override `.hscaffold/overrides/docs/specs/_templates/business-rule.md` gives the override's sections;\n- a decision lands in `06-decisions/` as `D1`, file `d1-*.md`, and its README gets a table;\n- the path returned uses `/`.\n\n`test_refusal.py` (`TestRefusal`), each case leaving the tree unchanged byte for byte:\n- criterion 5: `SESpecKindUnknown`, which lists the kinds, with `EXIT_CODE` 2;\n- criterion 6: owner F9 with no folder raises `SESpecOwnerFolderMissing`, naming `docs/specs/02-functional/f09-<name>/business-rules`, and creates no folder;\n- owner missing for br, owner given for d, and owner T01 for br each raise `SESpecOwnerInvalid`;\n- criterion 8: a directory in place of `business-rules/ids.md` makes the write fail (`SESpecPageUnwritable`), nothing changes, and once the directory is removed the next run still gives `BR-F4-08`;\n- a README with no `## Contents` raises `SESpecContentsUnparsable`, naming the line;\n- `modules.specs` false raises `SESpecModuleOff`;\n- `new` with no title raises `SESpecPageRequestInvalid`.\n\n`test_concurrency.py` (`TestConcurrency`):\n- criterion 4: two `SpecPageCreation` runs started together in two threads for br F4 give two different IDs (08 and 09), both pages exist, and both rows and both record lines are present;\n- a held `.ids.lock` with `lock_timeout_s=0.2` raises `SESpecIdLockTimeout`, naming the holder, and writes nothing;\n- a batch file of three pages gives three consecutive IDs in file order, and `new` prints three lines `<ID> <path>` (capture them with `capsys`).\n\nTests follow AGENT.md \"Tests\": one `Test<Subject>` class per file, no `__init__.py` and no mocks.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/spec/page/creation.py`\n\n`class SpecPageCreation(LifecycleFlow)`: the flow behind `hscaffold spec new` (UC-F4-02).\n\nThe base is `hscaffold.module.lifecycle.lifecycle.LifecycleFlow`. It gives:\n- `__init__(roots, scope=None, console=None, logger=None)`;\n- `_load_config() -> HarnessConfig`, which raises `SELifecycleConfigRefused`;\n- `CONFIG_FILE = \"harness.yaml\"`;\n- `console: TerminalConsole`, with `write(text: str) -> None`.\n\nClassVars:\n- `COMMAND = \"spec new\"`\n- `DEFAULT_FOLDER = \"docs/specs\"`\n- `MODULE_KEY = \"modules.specs\"`\n- `README = \"README.md\"`\n- `OWNER_PATTERN = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"`\n\n`__init__(self, roots: ScopeRoots, folder: Optional[str] = None, lock_timeout_s: Optional[float] = None, catalog: Optional[SpecKindCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`\n- It calls `super().__init__(roots, AiToolScope.PROJECT, console)` and then sets its own logger.\n- Attributes: `root` (`roots.project`), `folder: str` (`DEFAULT_FOLDER` when `None`), `lock_timeout_s` and `catalog` (a new `SpecKindCatalog()` when `None`).\n\n`owner_folder(self, kind: SpecKind, owner: Optional[str]) -> Path`: the folder the page goes in.\n- For a kind with an owner: `<root>/<folder>/<kind.section>/<f or t><owner number zero-padded to 2>-*/<kind.folder>`, the one folder matching the glob. `\"F4\"` gives `02-functional/f04-*/business-rules`, and `\"T01\"` gives `03-technical/t01-*/requirements`.\n- For a kind whose owner is `SpecOwnerKind.NONE`: `<root>/<folder>/<kind.section>`.\n- Raises `SESpecOwnerInvalid` when the owner is `None` for a kind that needs one, is given for a kind that takes none, does not match `OWNER_PATTERN`, or is `T` for a functional kind or `F` for a technical one.\n- Raises `SESpecOwnerFolderMissing` when no folder or kind folder exists. Its cause names the folder expected, relative to the root with `/`, such as `\"docs/specs/02-functional/f09-<name>/business-rules\"`.\n- Creates no folder.\n\n`create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`: create the pages in order, and return the ID text and the path relative to the project root with `/` of each, such as `(\"BR-F4-08\", \"docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-<name>.md\")`.\n- Before anything is locked, it:\n  - loads `harness.yaml` (`SELifecycleConfigRefused`);\n  - refuses `modules.specs` false (`SESpecModuleOff`);\n  - refuses a folder that is empty or absolute, or holds a `.` or `..` segment (`SESpecFolderInvalid`);\n  - resolves every kind with `catalog.find` (`SESpecKindUnknown`) and every owner folder.\n- Then, under one `IdAllocationLock(<root>/<folder>, lock_timeout_s)` released whatever happens, for each request in order:\n  - `SpecIdAllocator().next_id(kind, owner, owner folder)`;\n  - `PageFileName().file_name(id, title)`;\n  - `PageTemplateSource(root, folder).text(kind, config)`, then `.page(text, f\"# {kind.icon} {id.text} {title}\", breadcrumb, footer)`;\n  - the breadcrumb from `SpecPageNavigation().breadcrumb(<root>/<folder>, owner folder, f\"{kind.icon} {id.text} {title}\")`;\n  - the previous page: the page directly in the owner folder of the same kind and owner with the highest number below the new one (read with `SpecIdAllocator.parse`). Its link (`SpecPageNavigation.link`) goes into the footer (`SpecPageNavigation.footer`), and its text gets the new page's link (`SpecPageNavigation.linked`);\n  - the README row from `SpecFolderContents().added(readme text, readme, kind.icon, id, title, file name)` of `<owner folder>/README.md`;\n  - the record text from `RetiredIdRecord().render(owner folder, id)`;\n  - then one `SpecWriteTransaction().write` of the page, the previous page, the README and `ids.md`, the record last, so that a failure writes nothing and takes no ID.\n- Also raises `SESpecIdLockTimeout`, `SESpecContentsUnparsable` (also for a missing folder README), `SESpecNavigationUnparsable`, `SESpecIdRecordUnreadable`, `SESpecPageUnwritable` (also when the page file already exists), `SESpecPageRequestInvalid`, and the template errors of `PageTemplateSource.text`.\n\n`new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`:\n- builds the requests: one `SpecPageRequest(kind=kind, owner=owner, title=title)`, or `PageBatchFile().read(<root>/<batch>)`;\n- calls `create_all`;\n- prints `\"<ID> <path>\"` per page with `console.write`;\n- returns `ExitCode.SUCCESS`.\n- Raises `SESpecPageRequestInvalid` (exit 2) when both a batch and a kind or title are given, when neither is given, when the kind has no title, or when the model refuses the request. Also raises the errors of `create_all`.\n\nCollaborators, written by other tasks of this ticket:\n- `hscaffold.module.spec.page.kind.catalog.SpecKindCatalog(folder=None)`, with `kinds()` and `find(code) -> SpecKind`. The kinds are uc, fl, br, e, s, req, i, d, q. br has the icon 📏, the section `02-functional`, the folder `business-rules` and digits 2. d has the icon 📜, the section `06-decisions`, no folder, owner none and digits 1.\n- `hscaffold.module.spec.id.lock.IdAllocationLock(folder, timeout_s=None, poll_interval_s=None)`, with `acquire()`, `release()`, `holder()` and `FILE_NAME = \".ids.lock\"`.\n- `hscaffold.module.spec.id.record.RetiredIdRecord()`, with `read(folder)`, `render(folder, spec_id)` and `FILE_NAME = \"ids.md\"`.\n- `hscaffold.module.spec.id.allocator.SpecIdAllocator()`, with `parse(text, kind, owner) -> Optional[SpecId]` and `next_id(kind, owner, folder) -> SpecId`.\n- `hscaffold.module.spec.page.name.PageFileName()`, with `file_name(spec_id, title) -> str`.\n- `hscaffold.module.spec.page.batch.PageBatchFile()`, with `read(path) -> List[SpecPageRequest]`.\n- `hscaffold.module.spec.page.template.PageTemplateSource(root, folder)`, with `text(kind, config)` and `page(template_text, heading, breadcrumb, footer)`.\n- `hscaffold.module.spec.page.navigation.link.SpecPageNavigation()`, with `breadcrumb`, `link`, `footer` and `linked`.\n- `hscaffold.module.spec.page.navigation.contents.SpecFolderContents()`, with `ids` and `added`.\n- `hscaffold.module.spec.page.transaction.SpecWriteTransaction()`, with `write(texts)`.\n- The models `SpecKind`, `SpecOwnerKind`, `SpecId` and `SpecPageRequest` of `hscaffold.model.spec.{kind,id,page}`.\n\nExceptions, from `hscaffold.module.spec.exception`. Each takes `(cause, action)`, and `EXIT_CODE` is shown in brackets:\n- `SESpecContentsUnparsable` (FAILURE)\n- `SESpecIdLockTimeout` (FAILURE)\n- `SESpecIdRecordUnreadable` (FAILURE)\n- `SESpecKindCatalogUnreadable` (FAILURE)\n- `SESpecKindUnknown` (USAGE)\n- `SESpecNavigationUnparsable` (FAILURE)\n- `SESpecOwnerFolderMissing` (USAGE)\n- `SESpecOwnerInvalid` (USAGE)\n- `SESpecPageRequestInvalid` (USAGE)\n- `SESpecPageUnwritable` (FAILURE)\n- the existing `SESpecModuleOff` and `SESpecFolderInvalid`.",
    "done_when": "The four files exist and `uv run ruff check tests/module/spec/page/creation` passes. `uv run pytest tests/module/spec/page/creation -n 2` fails only because `hscaffold.module.spec.page.creation` and the modules it uses do not exist yet.",
    "interface": "`src/hscaffold/module/spec/page/creation.py`\n\n`class SpecPageCreation(LifecycleFlow)`: the flow behind `hscaffold spec new` (UC-F4-02).\n\nThe base is `hscaffold.module.lifecycle.lifecycle.LifecycleFlow`. It gives:\n- `__init__(roots, scope=None, console=None, logger=None)`;\n- `_load_config() -> HarnessConfig`, which raises `SELifecycleConfigRefused`;\n- `CONFIG_FILE = \"harness.yaml\"`;\n- `console: TerminalConsole`, with `write(text: str) -> None`.\n\nClassVars:\n- `COMMAND = \"spec new\"`\n- `DEFAULT_FOLDER = \"docs/specs\"`\n- `MODULE_KEY = \"modules.specs\"`\n- `README = \"README.md\"`\n- `OWNER_PATTERN = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"`\n\n`__init__(self, roots: ScopeRoots, folder: Optional[str] = None, lock_timeout_s: Optional[float] = None, catalog: Optional[SpecKindCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`\n- It calls `super().__init__(roots, AiToolScope.PROJECT, console)` and then sets its own logger.\n- Attributes: `root` (`roots.project`), `folder: str` (`DEFAULT_FOLDER` when `None`), `lock_timeout_s` and `catalog` (a new `SpecKindCatalog()` when `None`).\n\n`owner_folder(self, kind: SpecKind, owner: Optional[str]) -> Path`: the folder the page goes in.\n- For a kind with an owner: `<root>/<folder>/<kind.section>/<f or t><owner number zero-padded to 2>-*/<kind.folder>`, the one folder matching the glob. `\"F4\"` gives `02-functional/f04-*/business-rules`, and `\"T01\"` gives `03-technical/t01-*/requirements`.\n- For a kind whose owner is `SpecOwnerKind.NONE`: `<root>/<folder>/<kind.section>`.\n- Raises `SESpecOwnerInvalid` when the owner is `None` for a kind that needs one, is given for a kind that takes none, does not match `OWNER_PATTERN`, or is `T` for a functional kind or `F` for a technical one.\n- Raises `SESpecOwnerFolderMissing` when no folder or kind folder exists. Its cause names the folder expected, relative to the root with `/`, such as `\"docs/specs/02-functional/f09-<name>/business-rules\"`.\n- Creates no folder.\n\n`create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`: create the pages in order, and return the ID text and the path relative to the project root with `/` of each, such as `(\"BR-F4-08\", \"docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-<name>.md\")`.\n- Before anything is locked, it:\n  - loads `harness.yaml` (`SELifecycleConfigRefused`);\n  - refuses `modules.specs` false (`SESpecModuleOff`);\n  - refuses a folder that is empty or absolute, or holds a `.` or `..` segment (`SESpecFolderInvalid`);\n  - resolves every kind with `catalog.find` (`SESpecKindUnknown`) and every owner folder.\n- Then, under one `IdAllocationLock(<root>/<folder>, lock_timeout_s)` released whatever happens, for each request in order:\n  - `SpecIdAllocator().next_id(kind, owner, owner folder)`;\n  - `PageFileName().file_name(id, title)`;\n  - `PageTemplateSource(root, folder).text(kind, config)`, then `.page(text, f\"# {kind.icon} {id.text} {title}\", breadcrumb, footer)`;\n  - the breadcrumb from `SpecPageNavigation().breadcrumb(<root>/<folder>, owner folder, f\"{kind.icon} {id.text} {title}\")`;\n  - the previous page: the page directly in the owner folder of the same kind and owner with the highest number below the new one (read with `SpecIdAllocator.parse`). Its link (`SpecPageNavigation.link`) goes into the footer (`SpecPageNavigation.footer`), and its text gets the new page's link (`SpecPageNavigation.linked`);\n  - the README row from `SpecFolderContents().added(readme text, readme, kind.icon, id, title, file name)` of `<owner folder>/README.md`;\n  - the record text from `RetiredIdRecord().render(owner folder, id)`;\n  - then one `SpecWriteTransaction().write` of the page, the previous page, the README and `ids.md`, the record last, so that a failure writes nothing and takes no ID.\n- Also raises `SESpecIdLockTimeout`, `SESpecContentsUnparsable` (also for a missing folder README), `SESpecNavigationUnparsable`, `SESpecIdRecordUnreadable`, `SESpecPageUnwritable` (also when the page file already exists), `SESpecPageRequestInvalid`, and the template errors of `PageTemplateSource.text`.\n\n`new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`:\n- builds the requests: one `SpecPageRequest(kind=kind, owner=owner, title=title)`, or `PageBatchFile().read(<root>/<batch>)`;\n- calls `create_all`;\n- prints `\"<ID> <path>\"` per page with `console.write`;\n- returns `ExitCode.SUCCESS`.\n- Raises `SESpecPageRequestInvalid` (exit 2) when both a batch and a kind or title are given, when neither is given, when the kind has no title, or when the model refuses the request. Also raises the errors of `create_all`.\n\nCollaborators, written by other tasks of this ticket:\n- `hscaffold.module.spec.page.kind.catalog.SpecKindCatalog(folder=None)`, with `kinds()` and `find(code) -> SpecKind`. The kinds are uc, fl, br, e, s, req, i, d, q. br has the icon 📏, the section `02-functional`, the folder `business-rules` and digits 2. d has the icon 📜, the section `06-decisions`, no folder, owner none and digits 1.\n- `hscaffold.module.spec.id.lock.IdAllocationLock(folder, timeout_s=None, poll_interval_s=None)`, with `acquire()`, `release()`, `holder()` and `FILE_NAME = \".ids.lock\"`.\n- `hscaffold.module.spec.id.record.RetiredIdRecord()`, with `read(folder)`, `render(folder, spec_id)` and `FILE_NAME = \"ids.md\"`.\n- `hscaffold.module.spec.id.allocator.SpecIdAllocator()`, with `parse(text, kind, owner) -> Optional[SpecId]` and `next_id(kind, owner, folder) -> SpecId`.\n- `hscaffold.module.spec.page.name.PageFileName()`, with `file_name(spec_id, title) -> str`.\n- `hscaffold.module.spec.page.batch.PageBatchFile()`, with `read(path) -> List[SpecPageRequest]`.\n- `hscaffold.module.spec.page.template.PageTemplateSource(root, folder)`, with `text(kind, config)` and `page(template_text, heading, breadcrumb, footer)`.\n- `hscaffold.module.spec.page.navigation.link.SpecPageNavigation()`, with `breadcrumb`, `link`, `footer` and `linked`.\n- `hscaffold.module.spec.page.navigation.contents.SpecFolderContents()`, with `ids` and `added`.\n- `hscaffold.module.spec.page.transaction.SpecWriteTransaction()`, with `write(texts)`.\n- The models `SpecKind`, `SpecOwnerKind`, `SpecId` and `SpecPageRequest` of `hscaffold.model.spec.{kind,id,page}`.\n\nExceptions, from `hscaffold.module.spec.exception`. Each takes `(cause, action)`, and `EXIT_CODE` is shown in brackets:\n- `SESpecContentsUnparsable` (FAILURE)\n- `SESpecIdLockTimeout` (FAILURE)\n- `SESpecIdRecordUnreadable` (FAILURE)\n- `SESpecKindCatalogUnreadable` (FAILURE)\n- `SESpecKindUnknown` (USAGE)\n- `SESpecNavigationUnparsable` (FAILURE)\n- `SESpecOwnerFolderMissing` (USAGE)\n- `SESpecOwnerInvalid` (USAGE)\n- `SESpecPageRequestInvalid` (USAGE)\n- `SESpecPageUnwritable` (FAILURE)\n- the existing `SESpecModuleOff` and `SESpecFolderInvalid`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the hscaffold spec new command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/spec/test_new.py",
      "tests/command/spec/test_spec.py"
    ],
    "brief": "Write the tests, before the code, of the command `hscaffold spec new` of ticket T3.06, run through `HscaffoldCommand().application()` and `ErrorReport().guard` exactly as `tests/command/spec/test_init.py` does: a `tmp_path` project, `monkeypatch.chdir`, `HOME` and `USERPROFILE`, and the `ENVIRONMENT` without colour.\n\nUpdate `tests/command/spec/test_spec.py` so that the spec group also holds `new`, with its pinned help, and `spec --help` lists it.\n\nSpecifications applied:\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: the trigger, \"Commands and configuration\", \"Terminal screens\" (one line `<ID> <path>` per page), and error flows 2a, 2b and 2c (exit code 2).\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.\n- The repository layout, `docs/specs/03-technical/repository-layout.md`: `command/` holds no logic.\n- AGENT.md, \"The rule that is reversed\".\n\nThe project fixture holds a valid `harness.yaml` and a specs tree with `docs/specs/02-functional/f04-specifications/business-rules/README.md`. That README has a Contents table and the pages up to `BR-F4-07`, each with its footer, under READMEs with headings, as in the tests of `tests/module/spec/page/creation/`. Build it in the test class's own private helpers.\n\nCover:\n- `spec new br --owner F4 --title X` exits 0, prints exactly `BR-F4-08 docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-<name>.md`, and the file exists;\n- an unknown kind exits 2, the output lists `uc, fl, br, e, s, req, i, d, q`, and nothing is written;\n- owner F9 exits 2, names the folder expected and creates none;\n- no `--title` exits 2;\n- `--batch pages.json` with three pages prints three lines with consecutive IDs;\n- `--folder` other than `docs/specs` is used;\n- the command class holds no logic: `SpecNewCommand.NAME == \"new\"` and the pinned helps.\n\nTests follow AGENT.md \"Tests\": one `Test<Subject>` class per file, no `__init__.py` and no mocks.\n\nInterface (the tests and the code meet on it): `src/hscaffold/command/spec/new.py`\n\n`class SpecNewCommand(LifecycleCommand)`: the command class of `hscaffold spec new`.\n- The base is `hscaffold.command.lifecycle.LifecycleCommand`. It gives `NAME`, `HELP`, `_roots() -> ScopeRoots` (of `Path.cwd()` and `Path.home()`), `_leave(ctx: typer.Context, code: ExitCode) -> None`, the abstract `callback()` and `register(app: typer.Typer) -> None`.\n- The class holds no logic: no branch, loop, `try`, `with` or comprehension.\n\nClassVars:\n- `NAME = \"new\"`\n- `HELP = \"Create a specification page with its next free ID.\"`\n- `KIND_HELP = \"Kind of the page: uc, fl, br, e, s, req, i, d or q.\"`\n- `OWNER_HELP = \"Capability that owns the page, F<n> or T<nn>, none for d and q.\"`\n- `TITLE_HELP = \"Title of the page.\"`\n- `BATCH_HELP = \"JSON file with one object (kind, owner, title) per page.\"`\n- `FOLDER_HELP = \"Folder of the specifications, docs/specs when omitted.\"`\n\nMethods:\n- `__init__(self, logger: Optional[Logger] = None) -> None`: calls `super().__init__()` and then sets `self.logger = logger if logger else getLogger(__name__)`.\n- `callback(self) -> Callable[..., None]`: returns `self.new`.\n- `new(self, ctx: typer.Context, kind: Annotated[Optional[str], typer.Argument(help=SpecNewCommand.KIND_HELP)] = None, owner: Annotated[Optional[str], typer.Option(\"--owner\", help=SpecNewCommand.OWNER_HELP)] = None, title: Annotated[Optional[str], typer.Option(\"--title\", help=SpecNewCommand.TITLE_HELP)] = None, batch: Annotated[Optional[str], typer.Option(\"--batch\", help=SpecNewCommand.BATCH_HELP)] = None, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecNewCommand.FOLDER_HELP)] = None) -> None`. Its body logs at debug, runs `code = SpecPageCreation(self._roots(), folder).new(kind, owner, title, batch)`, then `self._leave(ctx, code)`.\n\n`src/hscaffold/command/spec/spec.py`: `SpecCommand.add_to` also runs `SpecNewCommand().register(group)`, after `SpecInitCommand`.\n\nThe command line:\n- `hscaffold spec new <kind> --owner <owner> --title \"<title>\" [--batch <file.json>] [--folder <path>]` prints `\"<ID> <path>\"` per page, with `/` separators.\n- Exit code 0 on success.\n- Exit code 2 for an unknown kind (the cause lists the kinds), a malformed owner or an owner with no folder (the cause names the folder expected), a missing title, or a bad batch file.\n- Exit code 1 for a failed write, an unparsable Contents or navigation, or a lock timeout.\n- The exceptions reach `ErrorReport.guard` of `HscaffoldCommand`, which prints their cause and action and exits with their `EXIT_CODE`.\n\nBuilt on `hscaffold.module.spec.page.creation.SpecPageCreation(roots: ScopeRoots, folder: Optional[str] = None, lock_timeout_s: Optional[float] = None, catalog=None, console=None, logger=None)`, with `.new(kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`.",
    "done_when": "Both files exist and `uv run ruff check tests/command/spec` passes. `uv run pytest tests/command/spec -n 2` fails only because `hscaffold.command.spec.new` does not exist yet and `new` is not registered.",
    "interface": "`src/hscaffold/command/spec/new.py`\n\n`class SpecNewCommand(LifecycleCommand)`: the command class of `hscaffold spec new`.\n- The base is `hscaffold.command.lifecycle.LifecycleCommand`. It gives `NAME`, `HELP`, `_roots() -> ScopeRoots` (of `Path.cwd()` and `Path.home()`), `_leave(ctx: typer.Context, code: ExitCode) -> None`, the abstract `callback()` and `register(app: typer.Typer) -> None`.\n- The class holds no logic: no branch, loop, `try`, `with` or comprehension.\n\nClassVars:\n- `NAME = \"new\"`\n- `HELP = \"Create a specification page with its next free ID.\"`\n- `KIND_HELP = \"Kind of the page: uc, fl, br, e, s, req, i, d or q.\"`\n- `OWNER_HELP = \"Capability that owns the page, F<n> or T<nn>, none for d and q.\"`\n- `TITLE_HELP = \"Title of the page.\"`\n- `BATCH_HELP = \"JSON file with one object (kind, owner, title) per page.\"`\n- `FOLDER_HELP = \"Folder of the specifications, docs/specs when omitted.\"`\n\nMethods:\n- `__init__(self, logger: Optional[Logger] = None) -> None`: calls `super().__init__()` and then sets `self.logger = logger if logger else getLogger(__name__)`.\n- `callback(self) -> Callable[..., None]`: returns `self.new`.\n- `new(self, ctx: typer.Context, kind: Annotated[Optional[str], typer.Argument(help=SpecNewCommand.KIND_HELP)] = None, owner: Annotated[Optional[str], typer.Option(\"--owner\", help=SpecNewCommand.OWNER_HELP)] = None, title: Annotated[Optional[str], typer.Option(\"--title\", help=SpecNewCommand.TITLE_HELP)] = None, batch: Annotated[Optional[str], typer.Option(\"--batch\", help=SpecNewCommand.BATCH_HELP)] = None, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecNewCommand.FOLDER_HELP)] = None) -> None`. Its body logs at debug, runs `code = SpecPageCreation(self._roots(), folder).new(kind, owner, title, batch)`, then `self._leave(ctx, code)`.\n\n`src/hscaffold/command/spec/spec.py`: `SpecCommand.add_to` also runs `SpecNewCommand().register(group)`, after `SpecInitCommand`.\n\nThe command line:\n- `hscaffold spec new <kind> --owner <owner> --title \"<title>\" [--batch <file.json>] [--folder <path>]` prints `\"<ID> <path>\"` per page, with `/` separators.\n- Exit code 0 on success.\n- Exit code 2 for an unknown kind (the cause lists the kinds), a malformed owner or an owner with no folder (the cause names the folder expected), a missing title, or a bad batch file.\n- Exit code 1 for a failed write, an unparsable Contents or navigation, or a lock timeout.\n- The exceptions reach `ErrorReport.guard` of `HscaffoldCommand`, which prints their cause and action and exits with their `EXIT_CODE`.\n\nBuilt on `hscaffold.module.spec.page.creation.SpecPageCreation(roots: ScopeRoots, folder: Optional[str] = None, lock_timeout_s: Optional[float] = None, catalog=None, console=None, logger=None)`, with `.new(kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Pydantic models of the specification kind, ID and page request",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/spec/kind/__init__.py",
      "src/hscaffold/model/spec/kind/enums.py",
      "src/hscaffold/model/spec/kind/kind.py",
      "src/hscaffold/model/spec/kind/exception/__init__.py",
      "src/hscaffold/model/spec/kind/exception/spec_kind_exceptions.py",
      "src/hscaffold/model/spec/id/__init__.py",
      "src/hscaffold/model/spec/id/id.py",
      "src/hscaffold/model/spec/id/exception/__init__.py",
      "src/hscaffold/model/spec/id/exception/spec_id_exceptions.py",
      "src/hscaffold/model/spec/page/__init__.py",
      "src/hscaffold/model/spec/page/request.py",
      "src/hscaffold/model/spec/page/exception/__init__.py",
      "src/hscaffold/model/spec/page/exception/spec_page_request_exceptions.py"
    ],
    "brief": "Write the three Pydantic models and the enum of ticket T3.06 in `src/hscaffold/model/spec/`, exactly as pinned below, so that the tests of K01 in `tests/model/spec/` pass.\n\nFollow the model of the existing `src/hscaffold/model/spec/template/template.py`: its banners, its validators with `cls._stripped(cls, value)`, and its exception file `model/spec/template/exception/spec_template_exceptions.py` with its `__init__.py`.\n\nSpecifications applied:\n- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`\n- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`\n- D25, `docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md`\n- The repository layout, `docs/specs/03-technical/repository-layout.md`, and D37: Pydantic models, never dataclasses. `model` imports only `hscaffold.model` and `hscaffold.exception` and never logs. No `@classmethod`.\n\nAGENT.md also applies: Google docstrings with `Attributes:`, `Args:`, `Returns:` and `Raises:`; kebab-case enum values (D38); messages `Invalid <field>: {value!r}.` then `Must be ...`; British English.\n\nInterface (the tests and the code meet on it): Package `hscaffold.model.spec`, with an `__init__.py` in each new folder.\n\nRules for every model (D37, AGENT.md \"Pydantic models\"):\n- `model` imports only `hscaffold.model` and `hscaffold.exception`, and never logs.\n- No `@classmethod`.\n- Validators are named `validate_<field>`, use `mode=\"before\"`, and raise the field's own exception with `(cause: str, action: str)`.\n- Every model has `ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True)`.\n- Strings are stripped and an empty one is refused. `None` becomes the default where there is one. A `bool` is refused where an `int` is expected.\n\n1. `src/hscaffold/model/spec/kind/enums.py`\n   - `@unique class SpecOwnerKind(StrEnum)`: `FUNCTIONAL = \"functional\"`, `NONE = \"none\"`, `TECHNICAL = \"technical\"`.\n\n2. `src/hscaffold/model/spec/kind/kind.py`\n   - `class SpecKind(BaseModel)`: one kind of page of the catalogue `kinds.yaml`.\n   - ClassVars:\n     - `CODE_PATTERN = r\"^[a-z]+$\"`\n     - `PREFIX_PATTERN = r\"^[A-Z]+$\"`\n     - `TEMPLATE_PATTERN = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"`\n     - `DIGITS_MIN = 1`\n     - `DIGITS_MAX = 4`\n   - Fields:\n     - `code: str`, such as `\"br\"`\n     - `prefix: str`, such as `\"BR\"`\n     - `template: str`: the template id of `templates.yaml`, such as `\"business-rule\"`\n     - `icon: str`: non-empty, such as `\"📏\"`\n     - `section: str`: a relative path below the specifications folder, with `/` separators, such as `\"02-functional\"`. It holds no `\\`, starts with no `/`, has no drive letter and no empty, `.` or `..` segment.\n     - `folder: Optional[str] = None`: one folder name matching `TEMPLATE_PATTERN` below the owner folder, such as `\"business-rules\"`. `None` when the pages sit in the section folder.\n     - `owner: SpecOwnerKind`\n     - `digits: int = 2`: the minimum width of the number, in `[DIGITS_MIN, DIGITS_MAX]`.\n   - `@model_validator(mode=\"after\")`: an owner `FUNCTIONAL` or `TECHNICAL` needs a folder, and `NONE` needs `folder` to be `None`. Otherwise it raises `SESpecKindInvalidFolder`.\n   - Exceptions, in `src/hscaffold/model/spec/kind/exception/spec_kind_exceptions.py`, re-exported by `exception/__init__.py` in a sorted `__all__`:\n     - `SEInvalidSpecKindException(SEInvalidModelException)` first;\n     - then, each a subclass of it: `SESpecKindInvalidCode`, `SESpecKindInvalidDigits`, `SESpecKindInvalidFolder`, `SESpecKindInvalidIcon`, `SESpecKindInvalidOwner`, `SESpecKindInvalidPrefix`, `SESpecKindInvalidSection`, `SESpecKindInvalidTemplate`.\n\n3. `src/hscaffold/model/spec/id/id.py`\n   - `class SpecId(BaseModel)`: one specification ID (E-F4-02).\n   - ClassVars:\n     - `PREFIX_PATTERN = r\"^[A-Z]+$\"`\n     - `OWNER_PATTERN = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"`\n     - `NUMBER_MIN = 1`\n     - `DIGITS_MIN = 1`\n     - `DIGITS_MAX = 4`\n   - Fields: `prefix: str`, `owner: Optional[str] = None`, `number: int` (at least `NUMBER_MIN`, `bool` refused), `digits: int = 2` (in `[DIGITS_MIN, DIGITS_MAX]`).\n   - Properties, under the public banner:\n     - `text -> str`: the prefix, the owner when there is one, and the number zero-padded to `digits`, joined with `-`. `SpecId(prefix=\"BR\", owner=\"F4\", number=8).text == \"BR-F4-08\"`, `SpecId(prefix=\"D\", number=25, digits=1).text == \"D25\"`, `SpecId(prefix=\"REQ\", owner=\"T01\", number=3).text == \"REQ-T01-03\"`.\n     - `slug -> str`: `text` lower-cased, such as `\"br-f4-08\"` or `\"d25\"`.\n   - Exceptions, in `src/hscaffold/model/spec/id/exception/spec_id_exceptions.py`, re-exported in a sorted `__all__`: `SEInvalidSpecIdException(SEInvalidModelException)` first, then `SESpecIdInvalidDigits`, `SESpecIdInvalidNumber`, `SESpecIdInvalidOwner`, `SESpecIdInvalidPrefix`.\n\n4. `src/hscaffold/model/spec/page/request.py`\n   - `class SpecPageRequest(BaseModel)`: one page to create, from the command line or one object of a batch file.\n   - Fields:\n     - `kind: str`: stripped, lower-cased, non-empty.\n     - `owner: Optional[str] = None`: stripped and upper-cased. An empty string becomes `None`.\n     - `title: str`: stripped, non-empty, one line. A value holding `\\n` or `\\r` is refused.\n   - Exceptions, in `src/hscaffold/model/spec/page/exception/spec_page_request_exceptions.py`, re-exported in a sorted `__all__`: `SEInvalidSpecPageRequestException(SEInvalidModelException)` first, then `SESpecPageRequestInvalidKind`, `SESpecPageRequestInvalidOwner`, `SESpecPageRequestInvalidTitle`.",
    "done_when": "`uv run pytest tests/model/spec -n 2`, `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass, and `uv run ruff check src/hscaffold/model/spec` passes.",
    "interface": "Package `hscaffold.model.spec`, with an `__init__.py` in each new folder.\n\nRules for every model (D37, AGENT.md \"Pydantic models\"):\n- `model` imports only `hscaffold.model` and `hscaffold.exception`, and never logs.\n- No `@classmethod`.\n- Validators are named `validate_<field>`, use `mode=\"before\"`, and raise the field's own exception with `(cause: str, action: str)`.\n- Every model has `ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True)`.\n- Strings are stripped and an empty one is refused. `None` becomes the default where there is one. A `bool` is refused where an `int` is expected.\n\n1. `src/hscaffold/model/spec/kind/enums.py`\n   - `@unique class SpecOwnerKind(StrEnum)`: `FUNCTIONAL = \"functional\"`, `NONE = \"none\"`, `TECHNICAL = \"technical\"`.\n\n2. `src/hscaffold/model/spec/kind/kind.py`\n   - `class SpecKind(BaseModel)`: one kind of page of the catalogue `kinds.yaml`.\n   - ClassVars:\n     - `CODE_PATTERN = r\"^[a-z]+$\"`\n     - `PREFIX_PATTERN = r\"^[A-Z]+$\"`\n     - `TEMPLATE_PATTERN = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"`\n     - `DIGITS_MIN = 1`\n     - `DIGITS_MAX = 4`\n   - Fields:\n     - `code: str`, such as `\"br\"`\n     - `prefix: str`, such as `\"BR\"`\n     - `template: str`: the template id of `templates.yaml`, such as `\"business-rule\"`\n     - `icon: str`: non-empty, such as `\"📏\"`\n     - `section: str`: a relative path below the specifications folder, with `/` separators, such as `\"02-functional\"`. It holds no `\\`, starts with no `/`, has no drive letter and no empty, `.` or `..` segment.\n     - `folder: Optional[str] = None`: one folder name matching `TEMPLATE_PATTERN` below the owner folder, such as `\"business-rules\"`. `None` when the pages sit in the section folder.\n     - `owner: SpecOwnerKind`\n     - `digits: int = 2`: the minimum width of the number, in `[DIGITS_MIN, DIGITS_MAX]`.\n   - `@model_validator(mode=\"after\")`: an owner `FUNCTIONAL` or `TECHNICAL` needs a folder, and `NONE` needs `folder` to be `None`. Otherwise it raises `SESpecKindInvalidFolder`.\n   - Exceptions, in `src/hscaffold/model/spec/kind/exception/spec_kind_exceptions.py`, re-exported by `exception/__init__.py` in a sorted `__all__`:\n     - `SEInvalidSpecKindException(SEInvalidModelException)` first;\n     - then, each a subclass of it: `SESpecKindInvalidCode`, `SESpecKindInvalidDigits`, `SESpecKindInvalidFolder`, `SESpecKindInvalidIcon`, `SESpecKindInvalidOwner`, `SESpecKindInvalidPrefix`, `SESpecKindInvalidSection`, `SESpecKindInvalidTemplate`.\n\n3. `src/hscaffold/model/spec/id/id.py`\n   - `class SpecId(BaseModel)`: one specification ID (E-F4-02).\n   - ClassVars:\n     - `PREFIX_PATTERN = r\"^[A-Z]+$\"`\n     - `OWNER_PATTERN = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"`\n     - `NUMBER_MIN = 1`\n     - `DIGITS_MIN = 1`\n     - `DIGITS_MAX = 4`\n   - Fields: `prefix: str`, `owner: Optional[str] = None`, `number: int` (at least `NUMBER_MIN`, `bool` refused), `digits: int = 2` (in `[DIGITS_MIN, DIGITS_MAX]`).\n   - Properties, under the public banner:\n     - `text -> str`: the prefix, the owner when there is one, and the number zero-padded to `digits`, joined with `-`. `SpecId(prefix=\"BR\", owner=\"F4\", number=8).text == \"BR-F4-08\"`, `SpecId(prefix=\"D\", number=25, digits=1).text == \"D25\"`, `SpecId(prefix=\"REQ\", owner=\"T01\", number=3).text == \"REQ-T01-03\"`.\n     - `slug -> str`: `text` lower-cased, such as `\"br-f4-08\"` or `\"d25\"`.\n   - Exceptions, in `src/hscaffold/model/spec/id/exception/spec_id_exceptions.py`, re-exported in a sorted `__all__`: `SEInvalidSpecIdException(SEInvalidModelException)` first, then `SESpecIdInvalidDigits`, `SESpecIdInvalidNumber`, `SESpecIdInvalidOwner`, `SESpecIdInvalidPrefix`.\n\n4. `src/hscaffold/model/spec/page/request.py`\n   - `class SpecPageRequest(BaseModel)`: one page to create, from the command line or one object of a batch file.\n   - Fields:\n     - `kind: str`: stripped, lower-cased, non-empty.\n     - `owner: Optional[str] = None`: stripped and upper-cased. An empty string becomes `None`.\n     - `title: str`: stripped, non-empty, one line. A value holding `\\n` or `\\r` is refused.\n   - Exceptions, in `src/hscaffold/model/spec/page/exception/spec_page_request_exceptions.py`, re-exported in a sorted `__all__`: `SEInvalidSpecPageRequestException(SEInvalidModelException)` first, then `SESpecPageRequestInvalidKind`, `SESpecPageRequestInvalidOwner`, `SESpecPageRequestInvalidTitle`.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Errors of page creation in the SESpecError family",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K03",
      "K04",
      "K05"
    ],
    "files": [
      "src/hscaffold/module/spec/exception/spec_errors.py",
      "src/hscaffold/module/spec/exception/__init__.py"
    ],
    "brief": "Add the errors of page creation (ticket T3.06) to the existing `SESpecError` family in `src/hscaffold/module/spec/exception/spec_errors.py`, and re-export them from its `__init__.py` in the sorted `__all__`.\n\nExit codes follow UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: an unknown kind, an owner with no folder and a usage error give 2 (`ExitCode.USAGE`), and other failures give 1 (`ExitCode.FAILURE`). Also see BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`, and BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`.\n\nKeep `SESpecError` first and the other classes sorted by name, as the existing file does, each with a Google docstring (`Raised when ...`) and its `Attributes:` `EXIT_CODE`. Update the docstring of `SESpecError` to say it covers the folder and its pages.\n\nAGENT.md, \"Exceptions\", and the convention rules `exception-shape`, `exception-exports` and `attribute-docs` apply. The tests that use these exceptions are those of K02 to K05.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/spec/exception/spec_errors.py` holds the existing `SESpecError(SEError)` family. Every exception takes `(cause: str, action: str)`, like every `SEException`, and has an `EXIT_CODE: ClassVar[ExitCode]` from `hscaffold.exception.enums`.\n\nAdd these, each a subclass of `SESpecError`, sorted by name among the existing ones:\n- `SESpecContentsUnparsable`, `EXIT_CODE = ExitCode.FAILURE`: the Contents of a folder README is missing or cannot be parsed. The cause names the README and the line to fix.\n- `SESpecIdLockTimeout`, `EXIT_CODE = ExitCode.FAILURE`: the ID lock is still held after the timeout. The cause names the holder.\n- `SESpecIdRecordUnreadable`, `EXIT_CODE = ExitCode.FAILURE`: the record of given IDs, `ids.md`, cannot be read.\n- `SESpecKindCatalogUnreadable`, `EXIT_CODE = ExitCode.FAILURE`: `kinds.yaml` is missing, unreadable, not YAML or invalid.\n- `SESpecKindUnknown`, `EXIT_CODE = ExitCode.USAGE`: the kind is not in the catalogue. The cause lists every known kind code.\n- `SESpecNavigationUnparsable`, `EXIT_CODE = ExitCode.FAILURE`: a README heading of the breadcrumb, or the heading or footer of the previous page, cannot be parsed. The cause names the file and the line.\n- `SESpecOwnerFolderMissing`, `EXIT_CODE = ExitCode.USAGE`: the owner's folder or its kind folder does not exist. The cause names the folder expected.\n- `SESpecOwnerInvalid`, `EXIT_CODE = ExitCode.USAGE`: the owner is missing, malformed or of the wrong type for the kind, or is given for a kind that takes none.\n- `SESpecPageRequestInvalid`, `EXIT_CODE = ExitCode.USAGE`: there is no kind or no title, both a page and `--batch` are given, the batch file is unreadable or invalid, the model refuses the request, or the title gives an empty file name.\n- `SESpecPageUnwritable`, `EXIT_CODE = ExitCode.FAILURE`: a file of the creation cannot be written, or the page file already exists. The cause gives the reason.\n\n`src/hscaffold/module/spec/exception/__init__.py` re-exports every one of them, with the existing ones, in a sorted `__all__`.",
    "done_when": "`uv run pytest tests/convention -n 2` and `uv run pytest tests/module/spec/folder tests/module/spec/template -n 2` pass, `uv run ruff check src/hscaffold/module/spec/exception` passes, and `python3 -c \"from hscaffold.module.spec.exception import SESpecKindUnknown, SESpecPageUnwritable\"` runs under `uv run`.",
    "interface": "`src/hscaffold/module/spec/exception/spec_errors.py` holds the existing `SESpecError(SEError)` family. Every exception takes `(cause: str, action: str)`, like every `SEException`, and has an `EXIT_CODE: ClassVar[ExitCode]` from `hscaffold.exception.enums`.\n\nAdd these, each a subclass of `SESpecError`, sorted by name among the existing ones:\n- `SESpecContentsUnparsable`, `EXIT_CODE = ExitCode.FAILURE`: the Contents of a folder README is missing or cannot be parsed. The cause names the README and the line to fix.\n- `SESpecIdLockTimeout`, `EXIT_CODE = ExitCode.FAILURE`: the ID lock is still held after the timeout. The cause names the holder.\n- `SESpecIdRecordUnreadable`, `EXIT_CODE = ExitCode.FAILURE`: the record of given IDs, `ids.md`, cannot be read.\n- `SESpecKindCatalogUnreadable`, `EXIT_CODE = ExitCode.FAILURE`: `kinds.yaml` is missing, unreadable, not YAML or invalid.\n- `SESpecKindUnknown`, `EXIT_CODE = ExitCode.USAGE`: the kind is not in the catalogue. The cause lists every known kind code.\n- `SESpecNavigationUnparsable`, `EXIT_CODE = ExitCode.FAILURE`: a README heading of the breadcrumb, or the heading or footer of the previous page, cannot be parsed. The cause names the file and the line.\n- `SESpecOwnerFolderMissing`, `EXIT_CODE = ExitCode.USAGE`: the owner's folder or its kind folder does not exist. The cause names the folder expected.\n- `SESpecOwnerInvalid`, `EXIT_CODE = ExitCode.USAGE`: the owner is missing, malformed or of the wrong type for the kind, or is given for a kind that takes none.\n- `SESpecPageRequestInvalid`, `EXIT_CODE = ExitCode.USAGE`: there is no kind or no title, both a page and `--batch` are given, the batch file is unreadable or invalid, the model refuses the request, or the title gives an empty file name.\n- `SESpecPageUnwritable`, `EXIT_CODE = ExitCode.FAILURE`: a file of the creation cannot be written, or the page file already exists. The cause gives the reason.\n\n`src/hscaffold/module/spec/exception/__init__.py` re-exports every one of them, with the existing ones, in a sorted `__all__`.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "ID allocation: lock, record of given IDs and allocator",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/spec/id/__init__.py",
      "src/hscaffold/module/spec/id/lock.py",
      "src/hscaffold/module/spec/id/record.py",
      "src/hscaffold/module/spec/id/allocator.py"
    ],
    "brief": "Write the ID allocation of ticket T3.06 in `src/hscaffold/module/spec/id/`, exactly as pinned below, so that the tests of K02 in `tests/module/spec/id/` pass.\n\nSpecifications applied:\n- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`\n- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`: IDs are never reused, and a record is kept beside the folder README (the Proposed option, taken by this ticket).\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: steps 3 and 4, flow 4a, error flow 3a and the non-functional notes.\n- The budgets `docs/specs/05-non-functional/reliability-and-repeatability.md` and `docs/specs/05-non-functional/platforms.md`: the lock must work on Windows, macOS and Linux, so use only `os.open` with `O_CREAT | O_EXCL`, never `fcntl` or `msvcrt`.\n\nAGENT.md applies:\n- one class per file, the two banners, async after sync;\n- the logger last and stored by the class itself;\n- every function logs (DEBUG for steps, INFO for what was done, ERROR just before each raise);\n- lazy log arguments;\n- `encoding=\"utf-8\"`;\n- messages one sentence per line with `# noqa: E501`;\n- no module-level code; `typing` generics, no `|` unions;\n- Google docstrings;\n- British English.\n\nInterface (the tests and the code meet on it): Package `hscaffold.module.spec.id`, in `src/hscaffold/module/spec/id/__init__.py`.\n\nEvery class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.\n\nBuilt on:\n- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder: Optional[str]`, `owner: SpecOwnerKind` and `digits: int = 2`.\n- `hscaffold.model.spec.kind.enums.SpecOwnerKind`: `FUNCTIONAL`, `NONE`, `TECHNICAL`.\n- `hscaffold.model.spec.id.id.SpecId`, with the fields `prefix: str`, `owner: Optional[str] = None`, `number: int` and `digits: int = 2`, and the properties `text` (`\"BR-F4-08\"`, `\"D25\"`) and `slug` (`\"br-f4-08\"`).\n\n1. `src/hscaffold/module/spec/id/lock.py`\n   - `class IdAllocationLock`: the lock of the ID allocation of one specifications folder. It is a file created exclusively (`os.open` with `O_CREAT | O_EXCL | O_WRONLY`), safe across processes and threads.\n   - ClassVars: `FILE_NAME = \".ids.lock\"`, `TIMEOUT_S = 10.0`, `POLL_INTERVAL_S = 0.05`.\n   - `__init__(self, folder: Path, timeout_s: Optional[float] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None) -> None`. Attributes: `folder`, `path` (`folder / FILE_NAME`), `timeout_s` (defaults to `TIMEOUT_S`), `poll_interval_s` (defaults to `POLL_INTERVAL_S`), and `held: bool` (`False` until acquired).\n   - `holder(self) -> Optional[str]`: the text of the lock file, `\"pid <pid> on <host> since <UTC ISO time>\"`, or `None` when the lock is free.\n   - `acquire(self) -> None`: create the lock file with the holder text, retrying every `poll_interval_s` up to `timeout_s`. Raises `SESpecIdLockTimeout`, whose cause names the holder, when the lock is still held.\n   - `release(self) -> None`: remove the lock file when this instance holds it. Otherwise it does nothing. It is safe to call twice.\n\n2. `src/hscaffold/module/spec/id/record.py`\n   - `class RetiredIdRecord`: the record of every ID that `spec new` gave in a folder, kept beside the folder README, so that the ID of a deleted page is never reused (BR-F4-02).\n   - ClassVars: `FILE_NAME = \"ids.md\"`, and `HEADER: str`, the text written above the list: a `# ` heading line, a blank line, one sentence saying the file is written by `hscaffold spec new` and must not be edited, and a blank line.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `read(self, folder: Path) -> List[str]`: the ID texts listed in `folder / FILE_NAME`, one line `- <ID>` each, in file order. `[]` when the file does not exist. Raises `SESpecIdRecordUnreadable` when the file cannot be read or is not UTF-8.\n   - `render(self, folder: Path, spec_id: SpecId) -> str`: the text of the record with the line `- <spec_id.text>` appended, with `HEADER` first when the file does not exist yet. Writes nothing. Raises `SESpecIdRecordUnreadable`.\n\n3. `src/hscaffold/module/spec/id/allocator.py`\n   - `class SpecIdAllocator`: the next free ID of a kind and owner (E-F4-02, BR-F4-02).\n   - `__init__(self, record: Optional[RetiredIdRecord] = None, logger: Optional[Logger] = None) -> None`. `record` defaults to a new `RetiredIdRecord()`.\n   - `parse(self, text: str, kind: SpecKind, owner: Optional[str]) -> Optional[SpecId]`: the ID that starts `text`, read without regard to case, when it is of the kind and owner. `text` is an ID (`\"BR-F4-07\"`) or a file name (`\"br-f4-07-x.md\"`).\n     - The number must be followed by the end of the text or by a character that is not a letter or a digit.\n     - `\"BR-F4-07\"` for kind br and owner F5 gives `None`. `\"D25\"` and `\"d25-x.md\"` give `D25` for kind d with owner `None`.\n     - The `SpecId` returned has `digits=kind.digits`. Returns `None` when nothing matches.\n   - `next_id(self, kind: SpecKind, owner: Optional[str], folder: Path) -> SpecId`: the highest number of the kind and owner plus one, or 1 when there is none, read from:\n     - (a) the file names directly in `folder`, and in every sub-folder when `kind.owner` is `SpecOwnerKind.NONE`;\n     - (b) `RetiredIdRecord.read(folder)`;\n     - (c) every ID of the kind and owner written in `folder / \"README.md\"`, when it exists.\n     - It never returns a number those hold. It only reads, and takes no lock: the caller holds an `IdAllocationLock`. Raises `SESpecIdRecordUnreadable`.\n\nExceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family of `src/hscaffold/module/spec/exception/spec_errors.py`). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` ClassVar from `hscaffold.exception.enums.ExitCode`:\n- `SESpecIdLockTimeout(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`: the ID lock is still held after the timeout. The cause names the holder.\n- `SESpecIdRecordUnreadable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`: the record `ids.md` cannot be read.",
    "done_when": "`uv run pytest tests/module/spec/id -n 2`, `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass, and `uv run ruff check src/hscaffold/module/spec/id` passes.",
    "interface": "Package `hscaffold.module.spec.id`, in `src/hscaffold/module/spec/id/__init__.py`.\n\nEvery class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.\n\nBuilt on:\n- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder: Optional[str]`, `owner: SpecOwnerKind` and `digits: int = 2`.\n- `hscaffold.model.spec.kind.enums.SpecOwnerKind`: `FUNCTIONAL`, `NONE`, `TECHNICAL`.\n- `hscaffold.model.spec.id.id.SpecId`, with the fields `prefix: str`, `owner: Optional[str] = None`, `number: int` and `digits: int = 2`, and the properties `text` (`\"BR-F4-08\"`, `\"D25\"`) and `slug` (`\"br-f4-08\"`).\n\n1. `src/hscaffold/module/spec/id/lock.py`\n   - `class IdAllocationLock`: the lock of the ID allocation of one specifications folder. It is a file created exclusively (`os.open` with `O_CREAT | O_EXCL | O_WRONLY`), safe across processes and threads.\n   - ClassVars: `FILE_NAME = \".ids.lock\"`, `TIMEOUT_S = 10.0`, `POLL_INTERVAL_S = 0.05`.\n   - `__init__(self, folder: Path, timeout_s: Optional[float] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None) -> None`. Attributes: `folder`, `path` (`folder / FILE_NAME`), `timeout_s` (defaults to `TIMEOUT_S`), `poll_interval_s` (defaults to `POLL_INTERVAL_S`), and `held: bool` (`False` until acquired).\n   - `holder(self) -> Optional[str]`: the text of the lock file, `\"pid <pid> on <host> since <UTC ISO time>\"`, or `None` when the lock is free.\n   - `acquire(self) -> None`: create the lock file with the holder text, retrying every `poll_interval_s` up to `timeout_s`. Raises `SESpecIdLockTimeout`, whose cause names the holder, when the lock is still held.\n   - `release(self) -> None`: remove the lock file when this instance holds it. Otherwise it does nothing. It is safe to call twice.\n\n2. `src/hscaffold/module/spec/id/record.py`\n   - `class RetiredIdRecord`: the record of every ID that `spec new` gave in a folder, kept beside the folder README, so that the ID of a deleted page is never reused (BR-F4-02).\n   - ClassVars: `FILE_NAME = \"ids.md\"`, and `HEADER: str`, the text written above the list: a `# ` heading line, a blank line, one sentence saying the file is written by `hscaffold spec new` and must not be edited, and a blank line.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `read(self, folder: Path) -> List[str]`: the ID texts listed in `folder / FILE_NAME`, one line `- <ID>` each, in file order. `[]` when the file does not exist. Raises `SESpecIdRecordUnreadable` when the file cannot be read or is not UTF-8.\n   - `render(self, folder: Path, spec_id: SpecId) -> str`: the text of the record with the line `- <spec_id.text>` appended, with `HEADER` first when the file does not exist yet. Writes nothing. Raises `SESpecIdRecordUnreadable`.\n\n3. `src/hscaffold/module/spec/id/allocator.py`\n   - `class SpecIdAllocator`: the next free ID of a kind and owner (E-F4-02, BR-F4-02).\n   - `__init__(self, record: Optional[RetiredIdRecord] = None, logger: Optional[Logger] = None) -> None`. `record` defaults to a new `RetiredIdRecord()`.\n   - `parse(self, text: str, kind: SpecKind, owner: Optional[str]) -> Optional[SpecId]`: the ID that starts `text`, read without regard to case, when it is of the kind and owner. `text` is an ID (`\"BR-F4-07\"`) or a file name (`\"br-f4-07-x.md\"`).\n     - The number must be followed by the end of the text or by a character that is not a letter or a digit.\n     - `\"BR-F4-07\"` for kind br and owner F5 gives `None`. `\"D25\"` and `\"d25-x.md\"` give `D25` for kind d with owner `None`.\n     - The `SpecId` returned has `digits=kind.digits`. Returns `None` when nothing matches.\n   - `next_id(self, kind: SpecKind, owner: Optional[str], folder: Path) -> SpecId`: the highest number of the kind and owner plus one, or 1 when there is none, read from:\n     - (a) the file names directly in `folder`, and in every sub-folder when `kind.owner` is `SpecOwnerKind.NONE`;\n     - (b) `RetiredIdRecord.read(folder)`;\n     - (c) every ID of the kind and owner written in `folder / \"README.md\"`, when it exists.\n     - It never returns a number those hold. It only reads, and takes no lock: the caller holds an `IdAllocationLock`. Raises `SESpecIdRecordUnreadable`.\n\nExceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family of `src/hscaffold/module/spec/exception/spec_errors.py`). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` ClassVar from `hscaffold.exception.enums.ExitCode`:\n- `SESpecIdLockTimeout(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`: the ID lock is still held after the timeout. The cause names the holder.\n- `SESpecIdRecordUnreadable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`: the record `ids.md` cannot be read.",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "Kind catalogue, page file name and batch file",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/spec/page/__init__.py",
      "src/hscaffold/module/spec/page/kind/__init__.py",
      "src/hscaffold/module/spec/page/kind/catalog.py",
      "src/hscaffold/module/spec/page/kind/kinds.yaml",
      "src/hscaffold/module/spec/page/name.py",
      "src/hscaffold/module/spec/page/batch.py"
    ],
    "brief": "Write the kind catalogue with its data `kinds.yaml`, the file name of a new page and the batch file reader of ticket T3.06, exactly as pinned below, so that the tests of K03 pass.\n\nModel the catalogue reader on `src/hscaffold/module/spec/template/set.py`, which reads `templates.yaml`. The kinds are data, so they go in YAML with kebab-case keys (AGENT.md \"Data and enums\", D38), never in Python.\n\nSpecifications applied:\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: the preconditions (kinds and owners), step 5, flow 1a, error flow 2b and the non-functional notes (file names valid on every system, at most 100 characters).\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.\n- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`.\n- D25, `docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md`.\n- The platforms budget, `docs/specs/05-non-functional/platforms.md`.\n\nThe kind nfr is left out because no template is shipped for it. This is an assumption of the plan.\n\nAGENT.md applies:\n- one class per file;\n- the logger last;\n- every function logs, and ERROR comes before each raise;\n- `encoding=\"utf-8\"`;\n- messages one sentence per line;\n- Google docstrings;\n- no module-level code.\n\nInterface (the tests and the code meet on it): Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.\n\nBuilt on:\n- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder: Optional[str] = None`, `owner: SpecOwnerKind` and `digits: int = 2`.\n- `hscaffold.model.spec.kind.enums.SpecOwnerKind`: `FUNCTIONAL = \"functional\"`, `NONE = \"none\"`, `TECHNICAL = \"technical\"`.\n- `hscaffold.model.spec.id.id.SpecId`, with the fields `prefix`, `owner: Optional[str] = None`, `number: int` and `digits: int = 2`, and the properties `text` (`\"BR-F4-08\"`) and `slug` (`\"br-f4-08\"`).\n- `hscaffold.model.spec.page.request.SpecPageRequest`, with the fields `kind: str`, `owner: Optional[str] = None` and `title: str`. It raises the `SEInvalidSpecPageRequestException` family.\n- `hscaffold.module.spec.template.set.SpecTemplateSet().entries()`.\n\n1. `src/hscaffold/module/spec/page/kind/catalog.py`, with its data `src/hscaffold/module/spec/page/kind/kinds.yaml`\n   - `class SpecKindCatalog`: the catalogue of the kinds of page, read from `kinds.yaml`.\n   - ClassVars: `CATALOG_FILE = \"kinds.yaml\"`, `LIST_KEY = \"kinds\"`.\n   - `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `folder` defaults to the folder of `catalog.py`.\n   - `kinds(self) -> List[SpecKind]`: the entries in file order. Raises `SESpecKindCatalogUnreadable` when the file is missing, cannot be read, is not YAML, is not a mapping with a list under `kinds`, holds an entry `SpecKind` refuses, or holds two entries that share a code or a prefix.\n   - `find(self, code: str) -> SpecKind`: the kind whose code is `code`, stripped and lower-cased. Raises `SESpecKindUnknown`, whose cause lists every code of the catalogue in file order, joined with `\", \"`: `uc, fl, br, e, s, req, i, d, q`. Also raises `SESpecKindCatalogUnreadable`.\n   - `kinds.yaml` holds a list under `kinds`. Each entry has the keys `code`, `prefix`, `template`, `icon`, `section`, `folder`, `owner` and `digits`, in this order:\n\n     | code | prefix | template | icon | section | folder | owner | digits |\n     | --- | --- | --- | --- | --- | --- | --- | --- |\n     | uc | UC | use-case | 📝 | 02-functional | use-cases | functional | 2 |\n     | fl | FL | flow | 🔀 | 02-functional | flows | functional | 2 |\n     | br | BR | business-rule | 📏 | 02-functional | business-rules | functional | 2 |\n     | e | E | entity | 🗃️ | 02-functional | data | functional | 2 |\n     | s | S | screen | 🖥️ | 02-functional | screens | functional | 2 |\n     | req | REQ | requirement | 📌 | 03-technical | requirements | technical | 2 |\n     | i | I | interface | 🔌 | 03-technical | interfaces | technical | 2 |\n     | d | D | decision | 📜 | 06-decisions | null | none | 1 |\n     | q | Q | question | ❓ | 07-questions | null | none | 1 |\n\n2. `src/hscaffold/module/spec/page/name.py`\n   - `class PageFileName`: the file name of a new page, valid on Windows, macOS and Linux.\n   - ClassVars: `SUFFIX = \".md\"`, `NAME_CHARS_MAX = 100`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `slug(self, title: str) -> str`: the title folded to ASCII (`unicodedata` NFKD, with what is not ASCII dropped) and lower-cased. Every run of characters outside `[a-z0-9]` becomes one `-`, and `-` is stripped at both ends. `\"Copies are masked\"` gives `\"copies-are-masked\"`, and `\"A page keeps its template's sections\"` gives `\"a-page-keeps-its-template-s-sections\"`.\n   - `file_name(self, spec_id: SpecId, title: str) -> str`: `\"<spec_id.slug>-<slug(title)>.md\"`. When it is longer than `NAME_CHARS_MAX` characters with its suffix, the slug is cut at its last `-` that keeps it within the limit (a hard cut when there is none). `SpecId BR-F4-08` with `\"Copies are masked\"` gives `\"br-f4-08-copies-are-masked.md\"`. Raises `SESpecPageRequestInvalid` when `slug(title)` is empty.\n\n3. `src/hscaffold/module/spec/page/batch.py`\n   - `class PageBatchFile`: the batch file of `--batch`, a JSON list with one object per page.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `read(self, path: Path) -> List[SpecPageRequest]`: the requests in file order. Each object `{\"kind\", \"owner\", \"title\"}` is validated by `SpecPageRequest.model_validate`. Raises `SESpecPageRequestInvalid` when the file is missing, cannot be read, is not UTF-8, is not JSON or is not a non-empty list, or when an object is refused. The cause then names the object's index.\n\nExceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` from `hscaffold.exception.enums.ExitCode`:\n- `SESpecKindCatalogUnreadable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`.\n- `SESpecKindUnknown(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`. The cause lists every known kind code.\n- `SESpecPageRequestInvalid(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`.",
    "done_when": "`uv run pytest tests/module/spec/page/kind tests/module/spec/page/test_name.py tests/module/spec/page/test_batch.py -n 2`, `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass, and `uv run ruff check src/hscaffold/module/spec/page` passes.",
    "interface": "Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.\n\nBuilt on:\n- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder: Optional[str] = None`, `owner: SpecOwnerKind` and `digits: int = 2`.\n- `hscaffold.model.spec.kind.enums.SpecOwnerKind`: `FUNCTIONAL = \"functional\"`, `NONE = \"none\"`, `TECHNICAL = \"technical\"`.\n- `hscaffold.model.spec.id.id.SpecId`, with the fields `prefix`, `owner: Optional[str] = None`, `number: int` and `digits: int = 2`, and the properties `text` (`\"BR-F4-08\"`) and `slug` (`\"br-f4-08\"`).\n- `hscaffold.model.spec.page.request.SpecPageRequest`, with the fields `kind: str`, `owner: Optional[str] = None` and `title: str`. It raises the `SEInvalidSpecPageRequestException` family.\n- `hscaffold.module.spec.template.set.SpecTemplateSet().entries()`.\n\n1. `src/hscaffold/module/spec/page/kind/catalog.py`, with its data `src/hscaffold/module/spec/page/kind/kinds.yaml`\n   - `class SpecKindCatalog`: the catalogue of the kinds of page, read from `kinds.yaml`.\n   - ClassVars: `CATALOG_FILE = \"kinds.yaml\"`, `LIST_KEY = \"kinds\"`.\n   - `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`. `folder` defaults to the folder of `catalog.py`.\n   - `kinds(self) -> List[SpecKind]`: the entries in file order. Raises `SESpecKindCatalogUnreadable` when the file is missing, cannot be read, is not YAML, is not a mapping with a list under `kinds`, holds an entry `SpecKind` refuses, or holds two entries that share a code or a prefix.\n   - `find(self, code: str) -> SpecKind`: the kind whose code is `code`, stripped and lower-cased. Raises `SESpecKindUnknown`, whose cause lists every code of the catalogue in file order, joined with `\", \"`: `uc, fl, br, e, s, req, i, d, q`. Also raises `SESpecKindCatalogUnreadable`.\n   - `kinds.yaml` holds a list under `kinds`. Each entry has the keys `code`, `prefix`, `template`, `icon`, `section`, `folder`, `owner` and `digits`, in this order:\n\n     | code | prefix | template | icon | section | folder | owner | digits |\n     | --- | --- | --- | --- | --- | --- | --- | --- |\n     | uc | UC | use-case | 📝 | 02-functional | use-cases | functional | 2 |\n     | fl | FL | flow | 🔀 | 02-functional | flows | functional | 2 |\n     | br | BR | business-rule | 📏 | 02-functional | business-rules | functional | 2 |\n     | e | E | entity | 🗃️ | 02-functional | data | functional | 2 |\n     | s | S | screen | 🖥️ | 02-functional | screens | functional | 2 |\n     | req | REQ | requirement | 📌 | 03-technical | requirements | technical | 2 |\n     | i | I | interface | 🔌 | 03-technical | interfaces | technical | 2 |\n     | d | D | decision | 📜 | 06-decisions | null | none | 1 |\n     | q | Q | question | ❓ | 07-questions | null | none | 1 |\n\n2. `src/hscaffold/module/spec/page/name.py`\n   - `class PageFileName`: the file name of a new page, valid on Windows, macOS and Linux.\n   - ClassVars: `SUFFIX = \".md\"`, `NAME_CHARS_MAX = 100`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `slug(self, title: str) -> str`: the title folded to ASCII (`unicodedata` NFKD, with what is not ASCII dropped) and lower-cased. Every run of characters outside `[a-z0-9]` becomes one `-`, and `-` is stripped at both ends. `\"Copies are masked\"` gives `\"copies-are-masked\"`, and `\"A page keeps its template's sections\"` gives `\"a-page-keeps-its-template-s-sections\"`.\n   - `file_name(self, spec_id: SpecId, title: str) -> str`: `\"<spec_id.slug>-<slug(title)>.md\"`. When it is longer than `NAME_CHARS_MAX` characters with its suffix, the slug is cut at its last `-` that keeps it within the limit (a hard cut when there is none). `SpecId BR-F4-08` with `\"Copies are masked\"` gives `\"br-f4-08-copies-are-masked.md\"`. Raises `SESpecPageRequestInvalid` when `slug(title)` is empty.\n\n3. `src/hscaffold/module/spec/page/batch.py`\n   - `class PageBatchFile`: the batch file of `--batch`, a JSON list with one object per page.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `read(self, path: Path) -> List[SpecPageRequest]`: the requests in file order. Each object `{\"kind\", \"owner\", \"title\"}` is validated by `SpecPageRequest.model_validate`. Raises `SESpecPageRequestInvalid` when the file is missing, cannot be read, is not UTF-8, is not JSON or is not a non-empty list, or when an object is refused. The cause then names the object's index.\n\nExceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` from `hscaffold.exception.enums.ExitCode`:\n- `SESpecKindCatalogUnreadable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`.\n- `SESpecKindUnknown(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`. The cause lists every known kind code.\n- `SESpecPageRequestInvalid(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Page template source, navigation, Contents and the write transaction",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/spec/page/template.py",
      "src/hscaffold/module/spec/page/transaction.py",
      "src/hscaffold/module/spec/page/navigation/__init__.py",
      "src/hscaffold/module/spec/page/navigation/link.py",
      "src/hscaffold/module/spec/page/navigation/contents.py"
    ],
    "brief": "Write how a new page's text, its navigation and its Contents row are built, and how a set of files is written all or none (ticket T3.06), exactly as pinned below, so that the tests of K04 pass.\n\nReuse what T3.05 built rather than copying it. `SpecFolder.render` in `src/hscaffold/module/spec/folder/folder.py` shows how to render a template with `TemplateRenderer`, merge the override with `OverrideFolder.merge_all`, and check it with `TemplateSectionCheck`.\n\nSpecifications applied:\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: steps 2, 6 and 7, error flows 6b and 7a, and the postconditions.\n- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`.\n- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`.\n- BR-F4-06, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md`.\n- REQ-T01-03, `docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md`.\n- The budgets `docs/specs/05-non-functional/reliability-and-repeatability.md` and `docs/specs/05-non-functional/platforms.md`: `os.replace`, and no POSIX-only call.\n\nThe file `src/hscaffold/module/spec/page/__init__.py` belongs to K10, which runs in the same wave: do not create it.\n\nAGENT.md applies:\n- one class per file, whose stems differ within the folder;\n- the logger last;\n- every function logs, and ERROR comes before each raise;\n- no file content is logged, only paths and counts;\n- `encoding=\"utf-8\"`;\n- Google docstrings;\n- no module-level code.\n\nInterface (the tests and the code meet on it): Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.\n\nBuilt on:\n- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder`, `owner` and `digits`.\n- `hscaffold.model.spec.id.id.SpecId`, with the properties `text` and `slug`.\n- `hscaffold.module.spec.template.set.SpecTemplateSet`, with `entries()` and `templates()`.\n- `hscaffold.module.spec.template.section.check.TemplateSectionCheck`, with `check(template: SpecTemplate, text: str, source: str) -> None`.\n- `hscaffold.managed.template.template.TemplateRenderer(templates)`, with `.render(template_id, config).text`.\n- `hscaffold.managed.override.folder.OverrideFolder(root)`, with `.merge_all(rendered: Mapping[str, str]) -> OverrideReport` (fields `merged`, `applied`) and `DEFAULT_FOLDER = \".hscaffold/overrides\"`.\n- `hscaffold.model.config.harness.config.config.HarnessConfig`.\n\n1. `src/hscaffold/module/spec/page/template.py`\n   - `class PageTemplateSource`: the template of a kind (the project's override if there is one, else the shipped one, BR-F4-06), and the text of a new page built from it.\n   - ClassVars: `TEMPLATES_FOLDER = \"_templates\"`, `STATUS_PREFIX = \"**Status:**\"`, `STATUS = \"⬜ to specify\"`.\n   - `__init__(self, root: Path, folder: str, template_set: Optional[SpecTemplateSet] = None, section_check: Optional[TemplateSectionCheck] = None, logger: Optional[Logger] = None) -> None`. `root` is the project root. `folder` is the specifications folder relative to it, with `/` separators (`\"docs/specs\"`).\n   - `text(self, kind: SpecKind, config: HarnessConfig) -> str`:\n     - the shipped template whose id is `kind.template`, rendered with `TemplateRenderer(template_set.templates()).render(id, config).text`;\n     - merged through `OverrideFolder(root).merge_all({f\"{folder}/_templates/{id}.md\": text})`, so that an override file at `.hscaffold/overrides/<folder>/_templates/<id>.md` replaces the shipped text;\n     - an override that applies is checked with `section_check.check(entry, merged text, f\".hscaffold/overrides/{folder}/_templates/{id}.md\")`.\n     - Raises `SESpecTemplateSetUnreadable` (also when no entry has the id), `SETemplateNotFound`, `SETemplateVariableMissing`, `SETemplateVariableInvalid`, `SESpecTemplateNoSection` and `SESpecTemplateSectionRemoved`.\n   - `page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`: the new page, made of, in order:\n     - the breadcrumb line;\n     - a blank line;\n     - the heading line (`\"# 📏 BR-F4-08 X\"`);\n     - a blank line;\n     - `\"**Status:** ⬜ to specify\"`;\n     - the template below its first `# ` line, unchanged but for its own `**Status:**` line, which is removed (every `## ` section is kept, in order);\n     - a blank line, `\"---\"`, a blank line, then the footer line and a final newline.\n\n2. `src/hscaffold/module/spec/page/navigation/link.py`\n   - `class SpecPageNavigation`: the breadcrumb, the footer and the next link of the previous page (E-F4-01).\n   - ClassVars: `SEPARATOR = \" › \"`, `FOOTER_SEPARATOR = \" · \"`, `PREVIOUS = \"⬅️\"`, `UP = \"⬆️ [Up](README.md)\"`, `NEXT = \"➡️\"`, `RULE = \"---\"`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `breadcrumb(self, specs_root: Path, folder: Path, last: str) -> str`: one part per `README.md`, from `specs_root` down to `folder`. Each part is `\"<icon> [<text>](<path>)\"`, taken from the README's first `# <icon> <text>` line, with the path relative to `folder` (`\"../../../README.md\"` down to `\"README.md\"`). The parts and then `last` (`\"📏 BR-F4-08 X\"`) are joined with `\" › \"`. Raises `SESpecNavigationUnparsable`, naming the README, when one is missing or has no `# ` heading with an icon and a text.\n   - `link(self, path: Path) -> str`: `\"[<heading without its icon>](<file name>)\"`, such as `\"[BR-F4-07 Every use case has its flowchart](br-f4-07-every-use-case-has-its-flowchart.md)\"`. Raises `SESpecNavigationUnparsable` when the page has no `# ` heading.\n   - `footer(self, previous_link: Optional[str]) -> str`: `\"⬅️ <previous_link> · ⬆️ [Up](README.md)\"`, or `\"⬆️ [Up](README.md)\"` when `previous_link` is `None`.\n   - `linked(self, text: str, path: Path, next_link: str) -> str`: the previous page's text, with `\"➡️ <next_link>\"` as the last part of its footer line, replacing a `➡️` part it already has. The footer line is the last non-empty line after the last `---` line, and holds `⬆️`. Raises `SESpecNavigationUnparsable`, naming `path` and the line, when there is no such footer.\n\n3. `src/hscaffold/module/spec/page/navigation/contents.py`\n   - `class SpecFolderContents`: the Contents table of a folder README.\n   - ClassVars: `HEADING = \"## Contents\"`, `TABLE_HEADER = \"| | ID | Page | Status |\"`, `TABLE_RULE = \"|---|---|---|---|\"`, `STATUS = \"⬜\"`, `CELLS = 4`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `ids(self, text: str, readme: Path) -> List[str]`: the IDs of the rows (their second cell), in order. Raises `SESpecContentsUnparsable`.\n   - `added(self, text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`: the README text with the row `\"| <icon> | <spec_id.text> | [<title>](<link>) | ⬜ |\"` after the last row of the table of its `## Contents` section.\n     - When the section has no table, a blank line, the header, the rule and the row are added at the end of the section, before the next `## ` heading or `---` line, or at the end of the text.\n     - Raises `SESpecContentsUnparsable`, whose cause names `\"<readme>:<line>\"`, when there is no `## Contents` heading (line 1) or a row of the table does not have `CELLS` cells.\n\n4. `src/hscaffold/module/spec/page/transaction.py`\n   - `class SpecWriteTransaction`: writes a set of files, all or none.\n   - ClassVars: `TEMPORARY_SUFFIX = \".hscaffold-tmp\"`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `write(self, texts: Mapping[Path, str]) -> None`: write every text as UTF-8 with its line endings unchanged, each first to a temporary sibling (`<name>.hscaffold-tmp`) and then moved with `os.replace`, in the order given.\n     - When one write fails, the files already replaced get back their previous bytes, those that did not exist are removed, every temporary file is removed, and `SESpecPageUnwritable` is raised with the reason (the path and `type(error).__name__`).\n     - It never creates a folder: a missing parent folder is a failure.\n\nExceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` from `hscaffold.exception.enums.ExitCode`:\n- `SESpecContentsUnparsable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause names the README and the line to fix.\n- `SESpecNavigationUnparsable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause names the file and the line.\n- `SESpecPageUnwritable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause gives the reason.\n- Existing ones: `SESpecTemplateSetUnreadable`, `SESpecTemplateNoSection`, `SESpecTemplateSectionRemoved`.",
    "done_when": "`uv run pytest tests/module/spec/page/test_template.py tests/module/spec/page/test_transaction.py tests/module/spec/page/navigation -n 2`, `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass, and `uv run ruff check src/hscaffold/module/spec/page` passes.",
    "interface": "Every class takes `logger: Optional[Logger] = None` as its last argument and stores `self.logger = logger if logger else getLogger(__name__)`.\n\nBuilt on:\n- `hscaffold.model.spec.kind.kind.SpecKind`, with the fields `code`, `prefix`, `template`, `icon`, `section`, `folder`, `owner` and `digits`.\n- `hscaffold.model.spec.id.id.SpecId`, with the properties `text` and `slug`.\n- `hscaffold.module.spec.template.set.SpecTemplateSet`, with `entries()` and `templates()`.\n- `hscaffold.module.spec.template.section.check.TemplateSectionCheck`, with `check(template: SpecTemplate, text: str, source: str) -> None`.\n- `hscaffold.managed.template.template.TemplateRenderer(templates)`, with `.render(template_id, config).text`.\n- `hscaffold.managed.override.folder.OverrideFolder(root)`, with `.merge_all(rendered: Mapping[str, str]) -> OverrideReport` (fields `merged`, `applied`) and `DEFAULT_FOLDER = \".hscaffold/overrides\"`.\n- `hscaffold.model.config.harness.config.config.HarnessConfig`.\n\n1. `src/hscaffold/module/spec/page/template.py`\n   - `class PageTemplateSource`: the template of a kind (the project's override if there is one, else the shipped one, BR-F4-06), and the text of a new page built from it.\n   - ClassVars: `TEMPLATES_FOLDER = \"_templates\"`, `STATUS_PREFIX = \"**Status:**\"`, `STATUS = \"⬜ to specify\"`.\n   - `__init__(self, root: Path, folder: str, template_set: Optional[SpecTemplateSet] = None, section_check: Optional[TemplateSectionCheck] = None, logger: Optional[Logger] = None) -> None`. `root` is the project root. `folder` is the specifications folder relative to it, with `/` separators (`\"docs/specs\"`).\n   - `text(self, kind: SpecKind, config: HarnessConfig) -> str`:\n     - the shipped template whose id is `kind.template`, rendered with `TemplateRenderer(template_set.templates()).render(id, config).text`;\n     - merged through `OverrideFolder(root).merge_all({f\"{folder}/_templates/{id}.md\": text})`, so that an override file at `.hscaffold/overrides/<folder>/_templates/<id>.md` replaces the shipped text;\n     - an override that applies is checked with `section_check.check(entry, merged text, f\".hscaffold/overrides/{folder}/_templates/{id}.md\")`.\n     - Raises `SESpecTemplateSetUnreadable` (also when no entry has the id), `SETemplateNotFound`, `SETemplateVariableMissing`, `SETemplateVariableInvalid`, `SESpecTemplateNoSection` and `SESpecTemplateSectionRemoved`.\n   - `page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`: the new page, made of, in order:\n     - the breadcrumb line;\n     - a blank line;\n     - the heading line (`\"# 📏 BR-F4-08 X\"`);\n     - a blank line;\n     - `\"**Status:** ⬜ to specify\"`;\n     - the template below its first `# ` line, unchanged but for its own `**Status:**` line, which is removed (every `## ` section is kept, in order);\n     - a blank line, `\"---\"`, a blank line, then the footer line and a final newline.\n\n2. `src/hscaffold/module/spec/page/navigation/link.py`\n   - `class SpecPageNavigation`: the breadcrumb, the footer and the next link of the previous page (E-F4-01).\n   - ClassVars: `SEPARATOR = \" › \"`, `FOOTER_SEPARATOR = \" · \"`, `PREVIOUS = \"⬅️\"`, `UP = \"⬆️ [Up](README.md)\"`, `NEXT = \"➡️\"`, `RULE = \"---\"`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `breadcrumb(self, specs_root: Path, folder: Path, last: str) -> str`: one part per `README.md`, from `specs_root` down to `folder`. Each part is `\"<icon> [<text>](<path>)\"`, taken from the README's first `# <icon> <text>` line, with the path relative to `folder` (`\"../../../README.md\"` down to `\"README.md\"`). The parts and then `last` (`\"📏 BR-F4-08 X\"`) are joined with `\" › \"`. Raises `SESpecNavigationUnparsable`, naming the README, when one is missing or has no `# ` heading with an icon and a text.\n   - `link(self, path: Path) -> str`: `\"[<heading without its icon>](<file name>)\"`, such as `\"[BR-F4-07 Every use case has its flowchart](br-f4-07-every-use-case-has-its-flowchart.md)\"`. Raises `SESpecNavigationUnparsable` when the page has no `# ` heading.\n   - `footer(self, previous_link: Optional[str]) -> str`: `\"⬅️ <previous_link> · ⬆️ [Up](README.md)\"`, or `\"⬆️ [Up](README.md)\"` when `previous_link` is `None`.\n   - `linked(self, text: str, path: Path, next_link: str) -> str`: the previous page's text, with `\"➡️ <next_link>\"` as the last part of its footer line, replacing a `➡️` part it already has. The footer line is the last non-empty line after the last `---` line, and holds `⬆️`. Raises `SESpecNavigationUnparsable`, naming `path` and the line, when there is no such footer.\n\n3. `src/hscaffold/module/spec/page/navigation/contents.py`\n   - `class SpecFolderContents`: the Contents table of a folder README.\n   - ClassVars: `HEADING = \"## Contents\"`, `TABLE_HEADER = \"| | ID | Page | Status |\"`, `TABLE_RULE = \"|---|---|---|---|\"`, `STATUS = \"⬜\"`, `CELLS = 4`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `ids(self, text: str, readme: Path) -> List[str]`: the IDs of the rows (their second cell), in order. Raises `SESpecContentsUnparsable`.\n   - `added(self, text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`: the README text with the row `\"| <icon> | <spec_id.text> | [<title>](<link>) | ⬜ |\"` after the last row of the table of its `## Contents` section.\n     - When the section has no table, a blank line, the header, the rule and the row are added at the end of the section, before the next `## ` heading or `---` line, or at the end of the text.\n     - Raises `SESpecContentsUnparsable`, whose cause names `\"<readme>:<line>\"`, when there is no `## Contents` heading (line 1) or a row of the table does not have `CELLS` cells.\n\n4. `src/hscaffold/module/spec/page/transaction.py`\n   - `class SpecWriteTransaction`: writes a set of files, all or none.\n   - ClassVars: `TEMPORARY_SUFFIX = \".hscaffold-tmp\"`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `write(self, texts: Mapping[Path, str]) -> None`: write every text as UTF-8 with its line endings unchanged, each first to a temporary sibling (`<name>.hscaffold-tmp`) and then moved with `os.replace`, in the order given.\n     - When one write fails, the files already replaced get back their previous bytes, those that did not exist are removed, every temporary file is removed, and `SESpecPageUnwritable` is raised with the reason (the path and `type(error).__name__`).\n     - It never creates a folder: a missing parent folder is a failure.\n\nExceptions, from `hscaffold.module.spec.exception` (the `SESpecError` family). Each takes `(cause: str, action: str)` and has an `EXIT_CODE` from `hscaffold.exception.enums.ExitCode`:\n- `SESpecContentsUnparsable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause names the README and the line to fix.\n- `SESpecNavigationUnparsable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause names the file and the line.\n- `SESpecPageUnwritable(SESpecError)`, `EXIT_CODE = ExitCode.FAILURE`. The cause gives the reason.\n- Existing ones: `SESpecTemplateSetUnreadable`, `SESpecTemplateNoSection`, `SESpecTemplateSectionRemoved`.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "The page creation flow behind hscaffold spec new",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/spec/page/creation.py"
    ],
    "brief": "Write `SpecPageCreation`, the flow behind `hscaffold spec new` (ticket T3.06), exactly as pinned below, so that the tests of K05 in `tests/module/spec/page/creation/` pass. It puts together the classes of K09, K10 and K11.\n\nModel it on `SpecFolder` of `src/hscaffold/module/spec/folder/folder.py`: the `LifecycleFlow` base, `_load_config`, the `modules.specs` check, and the refusal of a folder that is not below the project root (`SESpecFolderInvalid`).\n\nWhat matters most:\n- Every refusal (kind, owner, folder, request) comes before the lock is taken.\n- The lock is released in a `finally`, whatever happens.\n- All the texts of one page are computed before anything is written, and are written in one `SpecWriteTransaction`, the record last. A failure or an unparsable Contents therefore writes nothing and takes no ID.\n- In a batch, each page is its own transaction under the one lock.\n\nSpecifications applied:\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`\n- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`\n- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`\n- BR-F4-06, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md`\n- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`\n- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`\n- REQ-T01-03, `docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md`\n- The budgets `docs/specs/05-non-functional/reliability-and-repeatability.md` and `docs/specs/05-non-functional/platforms.md`: paths printed with `/`.\n\nAGENT.md applies:\n- the logger last and never passed to `super().__init__` or to the collaborators it creates;\n- every function logs, and ERROR comes before each raise;\n- `match`/`case` on `SpecOwnerKind`;\n- no file content logged;\n- Google docstrings.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/spec/page/creation.py`\n\n`class SpecPageCreation(LifecycleFlow)`: the flow behind `hscaffold spec new` (UC-F4-02).\n\nThe base is `hscaffold.module.lifecycle.lifecycle.LifecycleFlow`. It gives:\n- `__init__(roots, scope=None, console=None, logger=None)`;\n- `_load_config() -> HarnessConfig`, which raises `SELifecycleConfigRefused`;\n- `CONFIG_FILE = \"harness.yaml\"`;\n- `console: TerminalConsole`, with `write(text: str) -> None`.\n\nClassVars:\n- `COMMAND = \"spec new\"`\n- `DEFAULT_FOLDER = \"docs/specs\"`\n- `MODULE_KEY = \"modules.specs\"`\n- `README = \"README.md\"`\n- `OWNER_PATTERN = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"`\n\n`__init__(self, roots: ScopeRoots, folder: Optional[str] = None, lock_timeout_s: Optional[float] = None, catalog: Optional[SpecKindCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`\n- It calls `super().__init__(roots, AiToolScope.PROJECT, console)` and then sets its own logger.\n- Attributes: `root` (`roots.project`), `folder: str` (`DEFAULT_FOLDER` when `None`), `lock_timeout_s` and `catalog` (a new `SpecKindCatalog()` when `None`).\n\n`owner_folder(self, kind: SpecKind, owner: Optional[str]) -> Path`: the folder the page goes in.\n- For a kind with an owner: `<root>/<folder>/<kind.section>/<f or t><owner number zero-padded to 2>-*/<kind.folder>`, the one folder matching the glob. `\"F4\"` gives `02-functional/f04-*/business-rules`, and `\"T01\"` gives `03-technical/t01-*/requirements`.\n- For a kind whose owner is `SpecOwnerKind.NONE`: `<root>/<folder>/<kind.section>`.\n- Raises `SESpecOwnerInvalid` when the owner is `None` for a kind that needs one, is given for a kind that takes none, does not match `OWNER_PATTERN`, or is `T` for a functional kind or `F` for a technical one.\n- Raises `SESpecOwnerFolderMissing` when no folder or kind folder exists. Its cause names the folder expected, relative to the root with `/`, such as `\"docs/specs/02-functional/f09-<name>/business-rules\"`.\n- Creates no folder.\n\n`create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`: create the pages in order, and return the ID text and the path relative to the project root with `/` of each, such as `(\"BR-F4-08\", \"docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-<name>.md\")`.\n- Before anything is locked, it:\n  - loads `harness.yaml` (`SELifecycleConfigRefused`);\n  - refuses `modules.specs` false (`SESpecModuleOff`);\n  - refuses a folder that is empty or absolute, or holds a `.` or `..` segment (`SESpecFolderInvalid`);\n  - resolves every kind with `catalog.find` (`SESpecKindUnknown`) and every owner folder.\n- Then, under one `IdAllocationLock(<root>/<folder>, lock_timeout_s)` released whatever happens, for each request in order:\n  - `SpecIdAllocator().next_id(kind, owner, owner folder)`;\n  - `PageFileName().file_name(id, title)`;\n  - `PageTemplateSource(root, folder).text(kind, config)`, then `.page(text, f\"# {kind.icon} {id.text} {title}\", breadcrumb, footer)`;\n  - the breadcrumb from `SpecPageNavigation().breadcrumb(<root>/<folder>, owner folder, f\"{kind.icon} {id.text} {title}\")`;\n  - the previous page: the page directly in the owner folder of the same kind and owner with the highest number below the new one (read with `SpecIdAllocator.parse`). Its link (`SpecPageNavigation.link`) goes into the footer (`SpecPageNavigation.footer`), and its text gets the new page's link (`SpecPageNavigation.linked`);\n  - the README row from `SpecFolderContents().added(readme text, readme, kind.icon, id, title, file name)` of `<owner folder>/README.md`;\n  - the record text from `RetiredIdRecord().render(owner folder, id)`;\n  - then one `SpecWriteTransaction().write` of the page, the previous page, the README and `ids.md`, the record last, so that a failure writes nothing and takes no ID.\n- Also raises `SESpecIdLockTimeout`, `SESpecContentsUnparsable` (also for a missing folder README), `SESpecNavigationUnparsable`, `SESpecIdRecordUnreadable`, `SESpecPageUnwritable` (also when the page file already exists), `SESpecPageRequestInvalid`, and the template errors of `PageTemplateSource.text`.\n\n`new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`:\n- builds the requests: one `SpecPageRequest(kind=kind, owner=owner, title=title)`, or `PageBatchFile().read(<root>/<batch>)`;\n- calls `create_all`;\n- prints `\"<ID> <path>\"` per page with `console.write`;\n- returns `ExitCode.SUCCESS`.\n- Raises `SESpecPageRequestInvalid` (exit 2) when both a batch and a kind or title are given, when neither is given, when the kind has no title, or when the model refuses the request. Also raises the errors of `create_all`.\n\nCollaborators, written by other tasks of this ticket:\n- `hscaffold.module.spec.page.kind.catalog.SpecKindCatalog(folder=None)`, with `kinds()` and `find(code) -> SpecKind`. The kinds are uc, fl, br, e, s, req, i, d, q. br has the icon 📏, the section `02-functional`, the folder `business-rules` and digits 2. d has the icon 📜, the section `06-decisions`, no folder, owner none and digits 1.\n- `hscaffold.module.spec.id.lock.IdAllocationLock(folder, timeout_s=None, poll_interval_s=None)`, with `acquire()`, `release()`, `holder()` and `FILE_NAME = \".ids.lock\"`.\n- `hscaffold.module.spec.id.record.RetiredIdRecord()`, with `read(folder)`, `render(folder, spec_id)` and `FILE_NAME = \"ids.md\"`.\n- `hscaffold.module.spec.id.allocator.SpecIdAllocator()`, with `parse(text, kind, owner) -> Optional[SpecId]` and `next_id(kind, owner, folder) -> SpecId`.\n- `hscaffold.module.spec.page.name.PageFileName()`, with `file_name(spec_id, title) -> str`.\n- `hscaffold.module.spec.page.batch.PageBatchFile()`, with `read(path) -> List[SpecPageRequest]`.\n- `hscaffold.module.spec.page.template.PageTemplateSource(root, folder)`, with `text(kind, config)` and `page(template_text, heading, breadcrumb, footer)`.\n- `hscaffold.module.spec.page.navigation.link.SpecPageNavigation()`, with `breadcrumb`, `link`, `footer` and `linked`.\n- `hscaffold.module.spec.page.navigation.contents.SpecFolderContents()`, with `ids` and `added`.\n- `hscaffold.module.spec.page.transaction.SpecWriteTransaction()`, with `write(texts)`.\n- The models `SpecKind`, `SpecOwnerKind`, `SpecId` and `SpecPageRequest` of `hscaffold.model.spec.{kind,id,page}`.\n\nExceptions, from `hscaffold.module.spec.exception`. Each takes `(cause, action)`, and `EXIT_CODE` is shown in brackets:\n- `SESpecContentsUnparsable` (FAILURE)\n- `SESpecIdLockTimeout` (FAILURE)\n- `SESpecIdRecordUnreadable` (FAILURE)\n- `SESpecKindCatalogUnreadable` (FAILURE)\n- `SESpecKindUnknown` (USAGE)\n- `SESpecNavigationUnparsable` (FAILURE)\n- `SESpecOwnerFolderMissing` (USAGE)\n- `SESpecOwnerInvalid` (USAGE)\n- `SESpecPageRequestInvalid` (USAGE)\n- `SESpecPageUnwritable` (FAILURE)\n- the existing `SESpecModuleOff` and `SESpecFolderInvalid`.",
    "done_when": "`uv run pytest tests/module/spec -n 2`, `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass, and `uv run ruff check src/hscaffold/module/spec/page` passes.",
    "interface": "`src/hscaffold/module/spec/page/creation.py`\n\n`class SpecPageCreation(LifecycleFlow)`: the flow behind `hscaffold spec new` (UC-F4-02).\n\nThe base is `hscaffold.module.lifecycle.lifecycle.LifecycleFlow`. It gives:\n- `__init__(roots, scope=None, console=None, logger=None)`;\n- `_load_config() -> HarnessConfig`, which raises `SELifecycleConfigRefused`;\n- `CONFIG_FILE = \"harness.yaml\"`;\n- `console: TerminalConsole`, with `write(text: str) -> None`.\n\nClassVars:\n- `COMMAND = \"spec new\"`\n- `DEFAULT_FOLDER = \"docs/specs\"`\n- `MODULE_KEY = \"modules.specs\"`\n- `README = \"README.md\"`\n- `OWNER_PATTERN = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"`\n\n`__init__(self, roots: ScopeRoots, folder: Optional[str] = None, lock_timeout_s: Optional[float] = None, catalog: Optional[SpecKindCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`\n- It calls `super().__init__(roots, AiToolScope.PROJECT, console)` and then sets its own logger.\n- Attributes: `root` (`roots.project`), `folder: str` (`DEFAULT_FOLDER` when `None`), `lock_timeout_s` and `catalog` (a new `SpecKindCatalog()` when `None`).\n\n`owner_folder(self, kind: SpecKind, owner: Optional[str]) -> Path`: the folder the page goes in.\n- For a kind with an owner: `<root>/<folder>/<kind.section>/<f or t><owner number zero-padded to 2>-*/<kind.folder>`, the one folder matching the glob. `\"F4\"` gives `02-functional/f04-*/business-rules`, and `\"T01\"` gives `03-technical/t01-*/requirements`.\n- For a kind whose owner is `SpecOwnerKind.NONE`: `<root>/<folder>/<kind.section>`.\n- Raises `SESpecOwnerInvalid` when the owner is `None` for a kind that needs one, is given for a kind that takes none, does not match `OWNER_PATTERN`, or is `T` for a functional kind or `F` for a technical one.\n- Raises `SESpecOwnerFolderMissing` when no folder or kind folder exists. Its cause names the folder expected, relative to the root with `/`, such as `\"docs/specs/02-functional/f09-<name>/business-rules\"`.\n- Creates no folder.\n\n`create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`: create the pages in order, and return the ID text and the path relative to the project root with `/` of each, such as `(\"BR-F4-08\", \"docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-<name>.md\")`.\n- Before anything is locked, it:\n  - loads `harness.yaml` (`SELifecycleConfigRefused`);\n  - refuses `modules.specs` false (`SESpecModuleOff`);\n  - refuses a folder that is empty or absolute, or holds a `.` or `..` segment (`SESpecFolderInvalid`);\n  - resolves every kind with `catalog.find` (`SESpecKindUnknown`) and every owner folder.\n- Then, under one `IdAllocationLock(<root>/<folder>, lock_timeout_s)` released whatever happens, for each request in order:\n  - `SpecIdAllocator().next_id(kind, owner, owner folder)`;\n  - `PageFileName().file_name(id, title)`;\n  - `PageTemplateSource(root, folder).text(kind, config)`, then `.page(text, f\"# {kind.icon} {id.text} {title}\", breadcrumb, footer)`;\n  - the breadcrumb from `SpecPageNavigation().breadcrumb(<root>/<folder>, owner folder, f\"{kind.icon} {id.text} {title}\")`;\n  - the previous page: the page directly in the owner folder of the same kind and owner with the highest number below the new one (read with `SpecIdAllocator.parse`). Its link (`SpecPageNavigation.link`) goes into the footer (`SpecPageNavigation.footer`), and its text gets the new page's link (`SpecPageNavigation.linked`);\n  - the README row from `SpecFolderContents().added(readme text, readme, kind.icon, id, title, file name)` of `<owner folder>/README.md`;\n  - the record text from `RetiredIdRecord().render(owner folder, id)`;\n  - then one `SpecWriteTransaction().write` of the page, the previous page, the README and `ids.md`, the record last, so that a failure writes nothing and takes no ID.\n- Also raises `SESpecIdLockTimeout`, `SESpecContentsUnparsable` (also for a missing folder README), `SESpecNavigationUnparsable`, `SESpecIdRecordUnreadable`, `SESpecPageUnwritable` (also when the page file already exists), `SESpecPageRequestInvalid`, and the template errors of `PageTemplateSource.text`.\n\n`new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`:\n- builds the requests: one `SpecPageRequest(kind=kind, owner=owner, title=title)`, or `PageBatchFile().read(<root>/<batch>)`;\n- calls `create_all`;\n- prints `\"<ID> <path>\"` per page with `console.write`;\n- returns `ExitCode.SUCCESS`.\n- Raises `SESpecPageRequestInvalid` (exit 2) when both a batch and a kind or title are given, when neither is given, when the kind has no title, or when the model refuses the request. Also raises the errors of `create_all`.\n\nCollaborators, written by other tasks of this ticket:\n- `hscaffold.module.spec.page.kind.catalog.SpecKindCatalog(folder=None)`, with `kinds()` and `find(code) -> SpecKind`. The kinds are uc, fl, br, e, s, req, i, d, q. br has the icon 📏, the section `02-functional`, the folder `business-rules` and digits 2. d has the icon 📜, the section `06-decisions`, no folder, owner none and digits 1.\n- `hscaffold.module.spec.id.lock.IdAllocationLock(folder, timeout_s=None, poll_interval_s=None)`, with `acquire()`, `release()`, `holder()` and `FILE_NAME = \".ids.lock\"`.\n- `hscaffold.module.spec.id.record.RetiredIdRecord()`, with `read(folder)`, `render(folder, spec_id)` and `FILE_NAME = \"ids.md\"`.\n- `hscaffold.module.spec.id.allocator.SpecIdAllocator()`, with `parse(text, kind, owner) -> Optional[SpecId]` and `next_id(kind, owner, folder) -> SpecId`.\n- `hscaffold.module.spec.page.name.PageFileName()`, with `file_name(spec_id, title) -> str`.\n- `hscaffold.module.spec.page.batch.PageBatchFile()`, with `read(path) -> List[SpecPageRequest]`.\n- `hscaffold.module.spec.page.template.PageTemplateSource(root, folder)`, with `text(kind, config)` and `page(template_text, heading, breadcrumb, footer)`.\n- `hscaffold.module.spec.page.navigation.link.SpecPageNavigation()`, with `breadcrumb`, `link`, `footer` and `linked`.\n- `hscaffold.module.spec.page.navigation.contents.SpecFolderContents()`, with `ids` and `added`.\n- `hscaffold.module.spec.page.transaction.SpecWriteTransaction()`, with `write(texts)`.\n- The models `SpecKind`, `SpecOwnerKind`, `SpecId` and `SpecPageRequest` of `hscaffold.model.spec.{kind,id,page}`.\n\nExceptions, from `hscaffold.module.spec.exception`. Each takes `(cause, action)`, and `EXIT_CODE` is shown in brackets:\n- `SESpecContentsUnparsable` (FAILURE)\n- `SESpecIdLockTimeout` (FAILURE)\n- `SESpecIdRecordUnreadable` (FAILURE)\n- `SESpecKindCatalogUnreadable` (FAILURE)\n- `SESpecKindUnknown` (USAGE)\n- `SESpecNavigationUnparsable` (FAILURE)\n- `SESpecOwnerFolderMissing` (USAGE)\n- `SESpecOwnerInvalid` (USAGE)\n- `SESpecPageRequestInvalid` (USAGE)\n- `SESpecPageUnwritable` (FAILURE)\n- the existing `SESpecModuleOff` and `SESpecFolderInvalid`.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "The command class of hscaffold spec new, registered in the spec group",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K12"
    ],
    "files": [
      "src/hscaffold/command/spec/new.py",
      "src/hscaffold/command/spec/spec.py"
    ],
    "brief": "Write `SpecNewCommand` in `src/hscaffold/command/spec/new.py` and register it in `SpecCommand.add_to` (`src/hscaffold/command/spec/spec.py`), exactly as pinned below, so that the tests of K06 in `tests/command/spec/` pass.\n\nCopy the shape of `SpecInitCommand` in `src/hscaffold/command/spec/init.py`. The command class holds no logic (no branch, loop, `try`, `with` or comprehension) and calls the module.\n\nSpecifications applied:\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`: the trigger, \"Commands and configuration\" and \"Terminal screens\".\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`.\n- The repository layout, `docs/specs/03-technical/repository-layout.md`.\n\nThe `AGENT.md` rules that apply here:\n- Typer is imported only in `command/`;\n- nothing reads `sys.argv`;\n- the convention scanners `command-logic`, `command-line-library` and `sys-argv`;\n- the logger last;\n- Google docstrings, whose `Notes:` give the usage and the exit codes as in `SpecInitCommand`.\n\nInterface (the tests and the code meet on it): `src/hscaffold/command/spec/new.py`\n\n`class SpecNewCommand(LifecycleCommand)`: the command class of `hscaffold spec new`.\n- The base is `hscaffold.command.lifecycle.LifecycleCommand`. It gives `NAME`, `HELP`, `_roots() -> ScopeRoots` (of `Path.cwd()` and `Path.home()`), `_leave(ctx: typer.Context, code: ExitCode) -> None`, the abstract `callback()` and `register(app: typer.Typer) -> None`.\n- The class holds no logic: no branch, loop, `try`, `with` or comprehension.\n\nClassVars:\n- `NAME = \"new\"`\n- `HELP = \"Create a specification page with its next free ID.\"`\n- `KIND_HELP = \"Kind of the page: uc, fl, br, e, s, req, i, d or q.\"`\n- `OWNER_HELP = \"Capability that owns the page, F<n> or T<nn>, none for d and q.\"`\n- `TITLE_HELP = \"Title of the page.\"`\n- `BATCH_HELP = \"JSON file with one object (kind, owner, title) per page.\"`\n- `FOLDER_HELP = \"Folder of the specifications, docs/specs when omitted.\"`\n\nMethods:\n- `__init__(self, logger: Optional[Logger] = None) -> None`: calls `super().__init__()` and then sets `self.logger = logger if logger else getLogger(__name__)`.\n- `callback(self) -> Callable[..., None]`: returns `self.new`.\n- `new(self, ctx: typer.Context, kind: Annotated[Optional[str], typer.Argument(help=SpecNewCommand.KIND_HELP)] = None, owner: Annotated[Optional[str], typer.Option(\"--owner\", help=SpecNewCommand.OWNER_HELP)] = None, title: Annotated[Optional[str], typer.Option(\"--title\", help=SpecNewCommand.TITLE_HELP)] = None, batch: Annotated[Optional[str], typer.Option(\"--batch\", help=SpecNewCommand.BATCH_HELP)] = None, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecNewCommand.FOLDER_HELP)] = None) -> None`. Its body logs at debug, runs `code = SpecPageCreation(self._roots(), folder).new(kind, owner, title, batch)`, then `self._leave(ctx, code)`.\n\n`src/hscaffold/command/spec/spec.py`: `SpecCommand.add_to` also runs `SpecNewCommand().register(group)`, after `SpecInitCommand`.\n\nThe command line:\n- `hscaffold spec new <kind> --owner <owner> --title \"<title>\" [--batch <file.json>] [--folder <path>]` prints `\"<ID> <path>\"` per page, with `/` separators.\n- Exit code 0 on success.\n- Exit code 2 for an unknown kind (the cause lists the kinds), a malformed owner or an owner with no folder (the cause names the folder expected), a missing title, or a bad batch file.\n- Exit code 1 for a failed write, an unparsable Contents or navigation, or a lock timeout.\n- The exceptions reach `ErrorReport.guard` of `HscaffoldCommand`, which prints their cause and action and exits with their `EXIT_CODE`.\n\nBuilt on `hscaffold.module.spec.page.creation.SpecPageCreation(roots: ScopeRoots, folder: Optional[str] = None, lock_timeout_s: Optional[float] = None, catalog=None, console=None, logger=None)`, with `.new(kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`.",
    "done_when": "`uv run pytest tests/command -n 2`, `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass, `uv run ruff check src/hscaffold/command/spec` passes, and `uv run hscaffold spec --help` lists `new`.",
    "interface": "`src/hscaffold/command/spec/new.py`\n\n`class SpecNewCommand(LifecycleCommand)`: the command class of `hscaffold spec new`.\n- The base is `hscaffold.command.lifecycle.LifecycleCommand`. It gives `NAME`, `HELP`, `_roots() -> ScopeRoots` (of `Path.cwd()` and `Path.home()`), `_leave(ctx: typer.Context, code: ExitCode) -> None`, the abstract `callback()` and `register(app: typer.Typer) -> None`.\n- The class holds no logic: no branch, loop, `try`, `with` or comprehension.\n\nClassVars:\n- `NAME = \"new\"`\n- `HELP = \"Create a specification page with its next free ID.\"`\n- `KIND_HELP = \"Kind of the page: uc, fl, br, e, s, req, i, d or q.\"`\n- `OWNER_HELP = \"Capability that owns the page, F<n> or T<nn>, none for d and q.\"`\n- `TITLE_HELP = \"Title of the page.\"`\n- `BATCH_HELP = \"JSON file with one object (kind, owner, title) per page.\"`\n- `FOLDER_HELP = \"Folder of the specifications, docs/specs when omitted.\"`\n\nMethods:\n- `__init__(self, logger: Optional[Logger] = None) -> None`: calls `super().__init__()` and then sets `self.logger = logger if logger else getLogger(__name__)`.\n- `callback(self) -> Callable[..., None]`: returns `self.new`.\n- `new(self, ctx: typer.Context, kind: Annotated[Optional[str], typer.Argument(help=SpecNewCommand.KIND_HELP)] = None, owner: Annotated[Optional[str], typer.Option(\"--owner\", help=SpecNewCommand.OWNER_HELP)] = None, title: Annotated[Optional[str], typer.Option(\"--title\", help=SpecNewCommand.TITLE_HELP)] = None, batch: Annotated[Optional[str], typer.Option(\"--batch\", help=SpecNewCommand.BATCH_HELP)] = None, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecNewCommand.FOLDER_HELP)] = None) -> None`. Its body logs at debug, runs `code = SpecPageCreation(self._roots(), folder).new(kind, owner, title, batch)`, then `self._leave(ctx, code)`.\n\n`src/hscaffold/command/spec/spec.py`: `SpecCommand.add_to` also runs `SpecNewCommand().register(group)`, after `SpecInitCommand`.\n\nThe command line:\n- `hscaffold spec new <kind> --owner <owner> --title \"<title>\" [--batch <file.json>] [--folder <path>]` prints `\"<ID> <path>\"` per page, with `/` separators.\n- Exit code 0 on success.\n- Exit code 2 for an unknown kind (the cause lists the kinds), a malformed owner or an owner with no folder (the cause names the folder expected), a missing title, or a bad batch file.\n- Exit code 1 for a failed write, an unparsable Contents or navigation, or a lock timeout.\n- The exceptions reach `ErrorReport.guard` of `HscaffoldCommand`, which prints their cause and action and exits with their `EXIT_CODE`.\n\nBuilt on `hscaffold.module.spec.page.creation.SpecPageCreation(roots: ScopeRoots, folder: Optional[str] = None, lock_timeout_s: Optional[float] = None, catalog=None, console=None, logger=None)`, with `.new(kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`.",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "READMEs of the spec module, the spec models and the command folder",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K08",
      "K09",
      "K10",
      "K11",
      "K12",
      "K13"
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
    "brief": "Update the three READMEs whose folders ticket T3.06 changes, and redraw their graphs, in the shape of the `readme` skill (`.claude/skills/readme/`) and TKT-29 (`docs/harness/rules/tkt-29.md`).\n\n- `src/hscaffold/module/spec/README.md`: add page creation. Cover:\n  - `page/creation.py`, the flow behind `spec new`;\n  - the kind catalogue `page/kind/kinds.yaml`;\n  - the file name and the batch file;\n  - the template source and its override;\n  - the breadcrumb, footer and Contents of `page/navigation/`;\n  - the all-or-none write transaction;\n  - `id/`: the `.ids.lock` lock, the `ids.md` record of given IDs and the allocator.\n  Explain, in prose and in the Mermaid diagram, the order of UC-F4-02 (refuse, lock, allocate, build every text, write all or none, release, print), and why a failed run takes no ID.\n- `src/hscaffold/model/spec/README.md`: add the models `SpecKind` with `SpecOwnerKind`, `SpecId` and `SpecPageRequest`, with their exceptions.\n- `src/hscaffold/command/README.md`: add `hscaffold spec new <kind> --owner --title [--batch] [--folder]`, its output `<ID> <path>` and its exit codes.\n\nRedraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nDo not touch the container READMEs (`src/hscaffold/README.md`, `src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`): the run redraws them.\n\nLink the specification pages by their IDs, as relative paths from each README:\n- UC-F4-02, `docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md`\n- BR-F4-01, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md`\n- BR-F4-02, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md`\n- BR-F4-03, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md`\n- BR-F4-06, `docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md`\n- E-F4-01, `docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md`\n- E-F4-02, `docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md`\n- D25, `docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md`\n\nWrite plain British English with no em dash. State only what the code and the specifications state.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` each print nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
