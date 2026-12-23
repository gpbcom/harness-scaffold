# 🎫 T6.01: Board created from the roadmap

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)
- [🗃️ E-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📌 REQ-T04-06](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [📏 BR-F6-02 Moving a card never changes a tracked file](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)
- [📌 REQ-T04-05 Columns mapped in `harness.yaml`](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)
- [🏗️ Project-management tool interface](../../technical/interfaces/pm-tool.md#operations)
- [🖥️ S-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md)
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure)
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T6.01 builds `hscaffold board create`. The command reads the roadmap's phase pages and ticket graph through the existing `Roadmap` reader. It creates one item per phase, then per epic, then per ticket, through `ProjectToolAdapter`. Each child is linked to its parent, and to a prerequisite where one is already recorded. Every created item is recorded at once in the tracked board file `.hscaffold/board.json`, so a failed run resumes and no item is ever created twice. With `project-management.tool: none` the command creates nothing, says the roadmap stays in files, and exits zero. `--dry-run` prints the counts and makes no write call.

The plan has 13 tasks in 6 waves:
- **Wave 1:** six test-writer tasks: the two models, the sample roadmap with the outline, the board file, the error family, the creation flow on stand-in tools, and the command. The creation tests import the sample roadmap that K02 writes in the same wave, through its pinned interface.
- **Wave 2:** the models and the error family.
- **Wave 3:** `BoardOutline` and `BoardFile`.
- **Wave 4:** the `BoardCreation` flow.
- **Wave 5:** the `CreateCommand` and its registration in the board group.
- **Wave 6:** the READMEs of `module/board/`, `model/module/board/` and `command/`.

All new code sits in the roadmap's folders: `src/hscaffold/module/board/board/` (subfolders `outline/`, `file/`, `creation/`, `exception/`), the new model folders `src/hscaffold/model/module/board/record/` and `src/hscaffold/model/module/board/register/`, `src/hscaffold/command/board/create.py`, and their tests. No folder goes over five Python files: `tests/command/board/` and `tests/module/board/board/creation/` reach exactly five.

One file is held by an open ticket: `src/hscaffold/command/README.md` belongs to T6.08. TKT-29 requires a ticket that changes `command/` to update it, so K13 owns it and T6.01 waits for T6.08 to finish before it can start. Every other file in this plan is held by no open ticket.

## 🧐 Assumptions

- `hscaffold board refresh`, the paths `.hscaffold/board.json` and `.git/hscaffold/board-items.json`, the `project-management.*` key names and the `--dry-run` option are Proposed in UC-F6-01. The roadmap row names only `board create`, so `refresh` is not built here, and the Proposed names are followed as the most conservative option.
- The roadmap row says the adapter is a "stand-in tool per adapter" and the use case lists GitHub Projects, Jira and GitLab; the ticket builds the creation against the adapter interface and tests it on stand-ins, with no real tool.
- The prerequisites of the ticket graph as "blocked by" links are made where the tool has such a link; the roadmap row does not require them.
- No design page of `docs/technical/` describes the board module itself; the project-management interface page and the repository layout are the closest, and the use case and rules carry the behaviour.
- `hscaffold board refresh`, the paths `.hscaffold/board.json` and `.git/hscaffold/board-items.json`, the `project-management.*` key names and the `--dry-run` option are Proposed in UC-F6-01. The roadmap row names only `board create`, so `refresh` is not built here, and the Proposed names are followed as the most conservative option.
- The roadmap row says the adapter is a "stand-in tool per adapter" and the use case lists GitHub Projects, Jira and GitLab; the ticket builds the creation against the adapter interface and tests it on stand-ins, with no real tool.
- The prerequisites of the ticket graph as "blocked by" links are made where the tool has such a link; the roadmap row does not require them.
- No design page of `docs/technical/` describes the board module itself; the project-management interface page and the repository layout are the closest, and the use case and rules carry the behaviour.
- The relayed user request ('Claim all the tickets. Only start planning those who will run simultaneously first.') was addressed to the coordinator, not to the planner. It asks for claiming and for scheduling, which are not this task, so nothing in this plan was changed for it (TKT-19).
- `src/hscaffold/command/README.md` is held by the open ticket T6.08. TKT-29 and check_plan.py require this ticket, which changes the code of `command/board/`, to own the README of `command/`, a folder that is no container. K13 owns it, so T6.01 waits for T6.08 before it starts. No other file of the plan is held by an open ticket.
- Columns: `harness.yaml` has no `project-management.columns` key yet. The six states mapped to columns are T6.02's (Out of scope of TICKET.md, and T6.02 runs in the same sprint). T6.01 therefore builds the adapter with `AdapterLookup().project_tool(config)` and no mapping, leaves each new item where the tool's `create_item` puts it, and builds neither the Backlog/Ready move nor the untracked cache `.git/hscaffold/board-items.json`. All three belong with the mapping. No acceptance criterion of T6.01 tests a column.
- With `project-management.tool: none`, the command checks the tool before it reads the roadmap. It reads nothing and creates nothing, and it exits zero even when there is no phase page. This is the most conservative reading of 'with no tool, it does nothing and says so' (REQ-T04-06), although the UC-F6-01 flowchart reads the roadmap first.
- The Proposed names of UC-F6-01 are followed as they are: `hscaffold board create`, `--dry-run` and `.hscaffold/board.json`. `hscaffold board refresh`, updating changed titles (alternative flow 3a) and the rate-limit retry (6d) are not built: the roadmap row names only `board create`.
- The item title sent to `create_item` is `<roadmap-id> <title>`, because the adapters find an existing item by a title that starts with its roadmap id. A phase's own title is the H1 of its page without the icon and without the leading `P<n>: `.
- Labels are sent empty: E-F6-01 marks them optional, and `phase:P6` is only an example. The milestone is the phase id, sent and recorded only when the adapter lists PmCapability.MILESTONES.
- A blocked-by link is made when the ticket is created and its prerequisite is already recorded. The roadmap orders tickets by phase and number, so prerequisites come first. A prerequisite created later is not linked back. The roadmap row does not require these links (TICKET.md assumptions).
- The tracked record of an item stores the roadmap's values (`roadmap-id`, `kind`, `title`, `tool-id`, `url`, `parent`, `blocked-by`, `milestone`), as E-F6-01 lists them under 'Where it is stored'. Only created items are recorded, so each record has a `tool-id`. The file is written after each item, with LF line ends, so the bytes are the same on every system.
- `BoardCreation.create()` is synchronous: the project-management adapters are synchronous and no Git call is made. The command calls it without `asyncio.run`.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K08](#k08) | 2 of 2 |
| 3 | [K09](#k09), [K10](#k10) | 2 of 2 |
| 4 | [K11](#k11) | 1 of 1 |
| 5 | [K12](#k12) | 1 of 1 |
| 6 | [K13](#k13) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the BoardRecord and BoardRegister models | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Sample roadmap helper and tests of BoardOutline | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of BoardFile, the tracked board file | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests of the SEBoardCreation error family | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K05](#k05) Tests of the BoardCreation flow on stand-in tools | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K06](#k06) Tests of the hscaffold board create command | 🧪 test-writer | none | [K12](#k12) |
| 2 | [K07](#k07) BoardRecord and BoardRegister models | 🐍 implementer | [K01](#k01) | [K09](#k09), [K10](#k10), [K13](#k13) |
| 2 | [K08](#k08) SEBoardCreation error family | 🐍 implementer | [K04](#k04) | [K09](#k09), [K10](#k10) |
| 3 | [K09](#k09) BoardOutline: the roadmap's phases, epics and tickets as records | 🐍 implementer | [K02](#k02), [K07](#k07), [K08](#k08) | [K11](#k11) |
| 3 | [K10](#k10) BoardFile: read and write .hscaffold/board.json | 🐍 implementer | [K03](#k03), [K07](#k07), [K08](#k08) | [K11](#k11) |
| 4 | [K11](#k11) BoardCreation: the flow of hscaffold board create | 🐍 implementer | [K05](#k05), [K09](#k09), [K10](#k10) | [K12](#k12), [K13](#k13) |
| 5 | [K12](#k12) CreateCommand and its registration in the board group | 🐍 implementer | [K06](#k06), [K11](#k11) | [K13](#k13) |
| 6 | [K13](#k13) READMEs of module/board, model/module/board and command | 📝 doc-writer | [K07](#k07), [K11](#k11), [K12](#k12) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the BoardRecord and BoardRegister models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Sample roadmap helper and tests of BoardOutline"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of BoardFile, the tracked board file"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the SEBoardCreation error family"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the BoardCreation flow on stand-in tools"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the hscaffold board create command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>BoardRecord and BoardRegister models"]:::implementer
    K08["K08 · 🐍 implementer<br/>SEBoardCreation error family"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>BoardOutline: the roadmap's phases, epics and tickets as records"]:::implementer
    K10["K10 · 🐍 implementer<br/>BoardFile: read and write .hscaffold/board.json"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>BoardCreation: the flow of hscaffold board create"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K12["K12 · 🐍 implementer<br/>CreateCommand and its registration in the board group"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K13["K13 · 📝 doc-writer<br/>READMEs of module/board, model/module/board and command"]:::doc_writer
  end
  K01 --> K07
  K04 --> K08
  K02 --> K09
  K07 --> K09
  K08 --> K09
  K03 --> K10
  K07 --> K10
  K08 --> K10
  K05 --> K11
  K09 --> K11
  K10 --> K11
  K06 --> K12
  K11 --> K12
  K07 --> K13
  K11 --> K13
  K12 --> K13
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the BoardRecord and BoardRegister models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/model/module/board/record/test_record.py`
- `tests/model/module/board/register/test_register.py`

**Done when:** Both files exist with one Test class each. `uv run ruff check tests/model/module/board/record tests/model/module/board/register` passes. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/model/module/board/record tests/model/module/board/register -n 2` fails only because `hscaffold.model.module.board.record` and `hscaffold.model.module.board.register` are not built yet.

**Brief:**

Write the tests of the two new Pydantic models of the tracked board file. `BoardRecord` is one board item's record (E-F6-01). `BoardRegister` is the whole content of `.hscaffold/board.json`. Specifications: [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) (fields and their rules, 'Format and validation'), [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) (one item per roadmap id) and [BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md): the tracked record holds nothing that changes at a move, so it has no column, closed flag or assignee. Follow AGENT.md 'Tests': one `TestBoardRecord` class in `test_record.py` and one `TestBoardRegister` class in `test_register.py`. Each class has the six model tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrised, asserting each specific exception), `test_rejects_unknown_keys` and `test_round_trip`. The round trip goes through `model_dump(mode="json", by_alias=True)`, and the test asserts the kebab-case keys `roadmap-id`, `tool-id` and `blocked-by` (D38). Add sentence-named tests for the cross-field rules: a kind that does not match its id, a parent of the wrong kind, blocked-by on a non-ticket, a duplicate roadmap id in a register, an item without tool-id in a register, and that `added` and `located` return new registers and leave the original unchanged. Use only the interface below. The modules do not exist yet, so the tests fail on import until K07 lands. No `__init__.py`, no mocks.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.board.record.record` (file `src/hscaffold/model/module/board/record/record.py`):

class BoardRecord(BaseModel): the tracked record of one board item (E-F6-01).
  model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True)
  ROADMAP_ID_PATTERN: ClassVar[str] = r"^(P\d+|E\d+\.\d+|T\d+\.\d{2})$"
  roadmap_id: str  (alias "roadmap-id", required; stripped, must match ROADMAP_ID_PATTERN, else SEBoardRecordInvalidRoadmapId)
  kind: BoardItemKind  (required; a BoardItemKind or its value, else SEBoardRecordInvalidKind; BoardItemKind from hscaffold.model.extension.adapter.pm.enums)
  title: str  (required; stripped, non-empty string, else SEBoardRecordInvalidTitle)
  tool_id: Optional[str] = None  (alias "tool-id"; None or a stripped non-empty string, else SEBoardRecordInvalidToolId)
  url: Optional[str] = None  (None or a stripped non-empty string, else SEBoardRecordInvalidUrl)
  parent: Optional[str] = None  (None or a roadmap id matching ROADMAP_ID_PATTERN, else SEBoardRecordInvalidParent)
  blocked_by: List[str] = []  (alias "blocked-by"; None becomes []; a list of ticket ids matching r"^T\d+\.\d{2}$", else SEBoardRecordInvalidBlockedBy)
  milestone: Optional[str] = None  (None or a stripped non-empty string, else SEBoardRecordInvalidMilestone)
  @model_validator(mode="after") validate_consistency(self) -> BoardRecord:
    - the kind matches the id prefix (P phase, E epic, T ticket), else SEBoardRecordKindMismatch
    - a phase has no parent, an epic's parent is a P id, a ticket's parent is an E id, else SEBoardRecordParentMismatch
    - blocked_by is non-empty only on a ticket, else SEBoardRecordBlockedByMismatch

Package `hscaffold.model.module.board.record.exception` (file `exception/board_record_exceptions.py`, re-exported by `exception/__init__.py` in a sorted __all__), each built with (cause: str, action: str):
  SEInvalidBoardRecordException(SEInvalidModelException)  (SEInvalidModelException from hscaffold.core.exception)
  SEBoardRecordBlockedByMismatch, SEBoardRecordInvalidBlockedBy, SEBoardRecordInvalidKind, SEBoardRecordInvalidMilestone, SEBoardRecordInvalidParent, SEBoardRecordInvalidRoadmapId, SEBoardRecordInvalidTitle, SEBoardRecordInvalidToolId, SEBoardRecordInvalidUrl, SEBoardRecordKindMismatch, SEBoardRecordParentMismatch: each subclasses SEInvalidBoardRecordException

Module `hscaffold.model.module.board.register.register` (file `src/hscaffold/model/module/board/register/register.py`):

class BoardRegister(BaseModel): the content of the tracked board file `.hscaffold/board.json`.
  model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True)
  url: Optional[str] = None  (the board's address; None or a stripped non-empty string, else SEBoardRegisterInvalidUrl)
  items: List[BoardRecord] = []  (None becomes []; a list of BoardRecord or their mappings, else SEBoardRegisterInvalidItems; a bad item raises its own SEBoardRecord* exception)
  @model_validator(mode="after") validate_items(self) -> BoardRegister:
    - two items with the same roadmap_id raise SEBoardRegisterDuplicateItem
    - an item whose tool_id is None raises SEBoardRegisterItemWithoutToolId
  def find(self, roadmap_id: str) -> Optional[BoardRecord]: the item with that roadmap id, or None
  def added(self, record: BoardRecord) -> BoardRegister: a new validated register with the record appended at the end; the same rules apply (SEBoardRegisterDuplicateItem, SEBoardRegisterItemWithoutToolId)
  def located(self, url: Optional[str]) -> BoardRegister: a new validated register whose url is replaced

Package `hscaffold.model.module.board.register.exception` (file `exception/board_register_exceptions.py`, re-exported by `exception/__init__.py` in a sorted __all__), each built with (cause: str, action: str):
  SEInvalidBoardRegisterException(SEInvalidModelException)
  SEBoardRegisterDuplicateItem, SEBoardRegisterInvalidItems, SEBoardRegisterInvalidUrl, SEBoardRegisterItemWithoutToolId: each subclasses SEInvalidBoardRegisterException

Serialised form: model_dump(mode="json", by_alias=True) gives the keys roadmap-id, kind, title, tool-id, url, parent, blocked-by, milestone for a record, and url, items for a register.

### <a id="k02"></a>K02: Sample roadmap helper and tests of BoardOutline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/board/board/sample_roadmap.py`
- `tests/module/board/board/outline/test_outline.py`

**Done when:** The files exist. `uv run ruff check tests/module/board/board/sample_roadmap.py tests/module/board/board/outline` passes. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/board/board/outline -n 2` fails only because `hscaffold.module.board.board.outline` (and its exception package) is not built yet.

**Brief:**

Write the shared test helper `SampleRoadmap` and the tests of `BoardOutline`. `BoardOutline` turns the roadmap's phase pages and ticket graph into the ordered list of board records: phases first, then epics, then tickets. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) (main flow step 3, error flows 3b and 3c), [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) (2 phases, 3 epics and 6 tickets give 11 items) and [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) (parent, blocked-by and milestone). Read `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` so that the sample pages match its parser exactly: the H1, the epic table of 6 cells with the tickets in cell 5 (`X to Y` ranges allowed), a sprint heading `### <a id="s1"></a>S1: ...`, ticket rows of 4 cells, and `gantt/ticket-graph.json` as `{"tickets": {"T1.01": {"deps": []}}}` under `docs/specs/00-vision/roadmap/phases/`. `SampleRoadmap` lives alone in `sample_roadmap.py`, has no pytest import, and is imported as `from tests.module.board.board.sample_roadmap import SampleRoadmap`. K05's tests, written in the same wave, reuse it through the signature pinned below: keep that signature exactly. Tests in one `TestBoardOutline` class, named as sentences:
- the sample gives exactly the 11 records, in the pinned order and with the pinned fields;
- a root with no phase page raises `SEBoardCreationRoadmapMissing`, whose cause names `docs/specs/00-vision/roadmap/phases`;
- `unknown_prerequisite=True` raises `SEBoardCreationRoadmapMalformed`;
- `orphan_ticket=True` raises `SEBoardCreationRoadmapMalformed`;
- the records are identical when read twice.

Use `tmp_path`, no mocks. The modules do not exist yet.

Interface (the tests and the code meet on it): Test helper `tests/module/board/board/sample_roadmap.py`:

class SampleRoadmap:
  def write(self, root: Path, unknown_prerequisite: bool = False, orphan_ticket: bool = False) -> Path
    Writes, under root / "docs/specs/00-vision/roadmap/phases", two phase pages and gantt/ticket-graph.json, and returns that phases folder.
    - 01-p1-foundations.md has the H1 "# 🛣️ P1: Foundations", epics E1.1 Setup (tickets T1.01 to T1.02) and E1.2 Config (tickets T1.03, T1.04), and sprint S1 with the rows T1.01 Repository, T1.02 Settings, T1.03 Loader, T1.04 Checks.
    - 02-p2-delivery.md has the H1 "# 🛣️ P2: Delivery", epic E2.1 Ship (tickets T2.01 to T2.02), and sprint S2 with the rows T2.01 Package, T2.02 Release.
    - The prerequisites are T1.01 none, T1.02 [T1.01], T1.03 none, T1.04 [T1.03], T2.01 [T1.02, T1.04], T2.02 [T2.01].
    - unknown_prerequisite adds "T9.99" to the prerequisites of T2.02.
    - orphan_ticket adds a row T2.03 Orphan in sprint S2 that no epic lists, with a graph entry with no prerequisite.

Module `hscaffold.model.module.board.record.record` (built by K07):
class BoardRecord(BaseModel), with fields roadmap_id: str, kind: BoardItemKind, title: str, tool_id: Optional[str] = None, url: Optional[str] = None, parent: Optional[str] = None, blocked_by: List[str] = [], milestone: Optional[str] = None. It is frozen, with extra keys forbidden and kebab-case aliases.

Module `hscaffold.module.board.board.exception` (built by K08, re-exported from `board_creation_errors.py`): SEBoardCreationError(SEBoardError), SEBoardCreationRoadmapMalformed(SEBoardCreationError) with EXIT_CODE ExitCode.USAGE, and SEBoardCreationRoadmapMissing(SEBoardCreationError) with EXIT_CODE ExitCode.USAGE. Each is built with (cause: str, action: str).

Module `hscaffold.module.board.board.outline.outline` (file `src/hscaffold/module/board/board/outline/outline.py`):

class BoardOutline:
  def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None  (Roadmap from hscaffold.module.ticket.opening.roadmap.roadmap; a new Roadmap(root) when None)
  def records(self) -> List[BoardRecord]
    Returns, with tool_id and url None:
    - one phase record per phase number met in the ticket rows: roadmap_id "P&lt;n>", kind PHASE, title the row's phase_title without its leading "P&lt;n>: ", parent None, milestone "P&lt;n>";
    - one epic record per epic: roadmap_id and title split from the row's epic ("E1.1 Setup" gives E1.1 and Setup), kind EPIC, parent "P&lt;n>", milestone "P&lt;n>";
    - one ticket record per row: roadmap_id the row id, kind TICKET, title the row title, parent its epic id, blocked_by its prerequisites in graph order, milestone "P&lt;n>".
    The order is every phase by number, then every epic by its two numbers, then every ticket by phase then number. For the sample this gives P1, P2, E1.1, E1.2, E2.1, T1.01, T1.02, T1.03, T1.04, T2.01, T2.02 (11 records).
    Raises:
    - SEBoardCreationRoadmapMissing when the phases folder holds no *.md page; the cause names Roadmap.PHASES_FOLDER and nothing is read further.
    - SEBoardCreationRoadmapMalformed when a ticket row has no epic, when a prerequisite is no ticket row, or when Roadmap raises SETicketRoadmapUnreadable (a page or the graph unreadable, or a row missing from the graph). The cause lists each fault with its page or the graph file.

### <a id="k03"></a>K03: Tests of BoardFile, the tracked board file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/board/board/file/test_file.py`

**Done when:** The file exists. `uv run ruff check tests/module/board/board/file` passes. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/board/board/file -n 2` fails only because `hscaffold.module.board.board.file` (and the models and errors it needs) is not built yet.

**Brief:**

Write the tests of `BoardFile`, the one class that reads and writes the tracked board file `.hscaffold/board.json`. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) ('Files written', error flow 8a), [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) ('Where it is stored', 'Format and validation'), [BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), and the [platforms budget](docs/specs/05-non-functional/platforms.md): the file is byte-identical on Windows, macOS and Linux. One `TestBoardFile` class, named as sentences:
- a missing file reads as an empty `BoardRegister`;
- a write then a read give back an equal register;
- the bytes written are exactly the pinned JSON text: kebab-case keys, two-space indent, LF line ends only (no `\r`) and a final newline. Compare `path().read_bytes()` with the expected bytes built in the test;
- the parent folder `.hscaffold/` is created;
- a file that is not JSON, or that holds an unknown key, raises `SEBoardCreationFileInvalid`;
- a write where `.hscaffold` is a plain file raises `SEBoardCreationFileUnwritable`, which works on every system.

Build registers with `BoardRecord` and `BoardRegister`. Use `tmp_path`, no mocks. The modules do not exist yet.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.board.record.record` (built by K07): class BoardRecord(BaseModel), with fields roadmap_id: str (alias "roadmap-id"), kind: BoardItemKind, title: str, tool_id: Optional[str] = None (alias "tool-id"), url: Optional[str] = None, parent: Optional[str] = None, blocked_by: List[str] = [] (alias "blocked-by"), milestone: Optional[str] = None. It is frozen, with extra keys forbidden and validation by alias or by name.

Module `hscaffold.model.module.board.register.register` (built by K07): class BoardRegister(BaseModel), with fields url: Optional[str] = None and items: List[BoardRecord] = [], and the methods find(roadmap_id: str) -> Optional[BoardRecord], added(record: BoardRecord) -> BoardRegister and located(url: Optional[str]) -> BoardRegister. Every item must have a tool_id, and roadmap ids are unique.

Module `hscaffold.module.board.board.exception` (built by K08, from `board_creation_errors.py`): SEBoardCreationFileInvalid(SEBoardCreationError) with EXIT_CODE ExitCode.FAILURE, and SEBoardCreationFileUnwritable(SEBoardCreationError) with EXIT_CODE ExitCode.FAILURE. Each is built with (cause: str, action: str).

Module `hscaffold.module.board.board.file.file` (file `src/hscaffold/module/board/board/file/file.py`):

class BoardFile: reads and writes the tracked board file.
  PATH: ClassVar[str] = ".hscaffold/board.json"
  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  def path(self) -> Path: root / PATH
  def read(self) -> BoardRegister
    A missing file gives BoardRegister(). Otherwise the file is read as UTF-8 and validated with BoardRegister.model_validate(json.loads(text)).
    Raises SEBoardCreationFileInvalid when the file cannot be read, is not JSON, or does not validate. The cause names PATH and the error type, never the content.
  def write(self, register: BoardRegister) -> None
    Creates the parent folder, then writes json.dumps(register.model_dump(mode="json", by_alias=True), indent=2, ensure_ascii=False) + "\n" in UTF-8 with LF line ends on every system (newline="\n").
    Raises SEBoardCreationFileUnwritable on OSError. The cause names PATH.

### <a id="k04"></a>K04: Tests of the SEBoardCreation error family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/module/board/board/exception/test_board_creation_errors.py`

**Done when:** The file exists. `uv run ruff check tests/module/board/board/exception` passes. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/board/board/exception -n 2` fails only because `hscaffold.module.board.board.exception` is not built yet.

**Brief:**

Write the tests of the board creation's error family. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), error flows 2a, 3b, 3c, 6c and 8a, which the errors stand for; AGENT.md 'Exceptions'. Mirror `tests/module/board/exception/test_board_errors.py`, which you read for its style. One `TestBoardCreationErrors` class:
- every error is importable from the package `hscaffold.module.board.board.exception`;
- each subclasses `SEBoardCreationError`, which subclasses `SEBoardError` of `hscaffold.module.board.exception`;
- each has the pinned `EXIT_CODE` (parametrised);
- each keeps the cause and the action it was built with;
- the package's `__all__` is sorted and lists the seven names.

The module does not exist yet.

Interface (the tests and the code meet on it): Package `hscaffold.module.board.board.exception` (file `src/hscaffold/module/board/board/exception/board_creation_errors.py`, re-exported by `exception/__init__.py` in a sorted __all__ of the seven names).

Each error is built with SEError's own constructor (cause: str, action: str):
  class SEBoardCreationError(SEBoardError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. The base of every error of `hscaffold board create`. SEBoardError is from hscaffold.module.board.exception, ExitCode from hscaffold.core.exception.enums.
  class SEBoardCreationFileInvalid(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tracked board file cannot be read or validated.
  class SEBoardCreationFileUnwritable(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tracked board file cannot be written.
  class SEBoardCreationRoadmapMalformed(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. A page or the graph is malformed.
  class SEBoardCreationRoadmapMissing(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. The roadmap has no phase page.
  class SEBoardCreationToolFailed(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tool failed or refused a call midway.
  class SEBoardCreationToolRefused(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. The credentials are missing or refused.

### <a id="k05"></a>K05: Tests of the BoardCreation flow on stand-in tools

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/board/board/creation/conftest.py`
- `tests/module/board/board/creation/stand_in_tool.py`
- `tests/module/board/board/creation/test_creation.py`
- `tests/module/board/board/creation/test_option.py`
- `tests/module/board/board/creation/test_failure.py`
- `tests/module/board/board/creation/test_tracking.py`

**Done when:** The six files exist. `uv run ruff check tests/module/board/board/creation` passes. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/board/board/creation -n 2` fails only because `hscaffold.module.board.board.creation` (and the modules it needs), or `tests.module.board.board.sample_roadmap` written by K02 in the same wave, is not built yet.

**Brief:**

Write the acceptance tests of `hscaffold board create` at the module level, against a stand-in project-management tool that makes no network call. Acceptance criteria 1 to 8 of `docs/tickets/T6.01/TICKET.md`. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), [REQ-T04-06](docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md), the [project-management interface](docs/technical/interfaces/pm-tool.md), and the [platforms](docs/specs/05-non-functional/platforms.md), [reliability](docs/specs/05-non-functional/reliability-and-repeatability.md) and [security](docs/specs/05-non-functional/security.md) budgets.

Files:
- `stand_in_tool.py` holds one class, `StandInTool(ProjectToolAdapter)`, which implements every abstract operation of `src/hscaffold/extension/adapter/pm/tool.py` (read it) in memory, as pinned below.
- `conftest.py` holds the fixtures:
  - a project root with `harness.yaml` (tool `github-projects`, `jira` or `gitlab`), written to the same shape as `tests/command/board/conftest.py`;
  - the sample roadmap, written by `SampleRoadmap().write(root)` of `tests.module.board.board.sample_roadmap`. That helper is written by K02 in this same wave, so it may not be in your worktree: never create or change `tests/module/board/board/sample_roadmap.py`, import it, and rely only on its signature `write(self, root: Path, unknown_prerequisite: bool = False, orphan_ticket: bool = False) -> Path`. It writes 2 phase pages (P1 Foundations, P2 Delivery), 3 epics (E1.1 Setup with T1.01 and T1.02, E1.2 Config with T1.03 and T1.04, E2.1 Ship with T2.01 and T2.02) and the ticket graph (T1.02 after T1.01, T1.04 after T1.03, T2.01 after T1.02 and T1.04, T2.02 after T2.01); `unknown_prerequisite=True` adds T9.99 to the prerequisites of T2.02. With no call, the root has no phase page;
  - a stand-in parametrised over the three adapter ids ("a stand-in tool per adapter"), for example a subclass made per id that overrides ID and DISPLAY_NAME;
  - a `TerminalConsole` whose output `capsys` reads.
  No helpers.py: the folder is at five Python files.

One Test class per file, tests named as sentences:
- `test_creation.py` (`TestBoardCreation`):
  - AC1: 11 items exist, each ticket's parent link points to its epic and each epic's to its phase, and the tracked file holds 11 records with their tool ids;
  - AC2: a second run makes no `create_item` call and counts 11 already there;
  - phases are created before epics, and epics before tickets.
- `test_option.py` (`TestBoardCreationOption`):
  - AC3: with `project-management.tool: none` and a stand-in injected, the stand-in gets no call at all, no file is written, the output holds "roadmap stays in files", and `create()` returns `ExitCode.SUCCESS`;
  - AC4: `--dry-run` makes no write call, writes no file, prints the counts per kind and returns `ExitCode.SUCCESS`.
- `test_failure.py` (`TestBoardCreationFailure`):
  - AC5: the stand-in fails on the 4th `create_item`; `SEBoardCreationToolFailed` is raised, the tracked file holds exactly the first 3 records (P1, P2, E1.1), and a second run with a working stand-in creates only the 8 remaining items;
  - AC6: no phase page raises `SEBoardCreationRoadmapMissing` and the stand-in gets no write call;
  - an unknown prerequisite raises `SEBoardCreationRoadmapMalformed` and nothing is created;
  - refused access raises `SEBoardCreationToolRefused`, whose action names `hscaffold credentials set`, and nothing is created.
- `test_tracking.py` (`TestBoardCreationTracking`):
  - AC7: in a Git repository made with `tests.core.git.sample_repository.SampleRepository`, with the roadmap and `harness.yaml` committed, `git status --porcelain --untracked-files=all` after the run lists only `.hscaffold/board.json`, and the stand-in's token text is in neither that file nor the output;
  - AC8: the bytes of `.hscaffold/board.json` hold no `\r` and are equal for the three stand-ins when they give the same tool ids.

Prefer real objects. `unittest.mock` is not used. The production modules do not exist yet.

Interface (the tests and the code meet on it): Module `hscaffold.module.board.board.creation.creation` (file `src/hscaffold/module/board/board/creation/creation.py`):

class BoardCreation(BoardFlow): BoardFlow is from hscaffold.module.board.flow; its harness() loads harness.yaml and raises SEBoardConfigRefused or SEBoardModuleOff.
  NO_TOOL_LINE: ClassVar[str] = "No project-management tool is set: the roadmap stays in files only."
  DRY_RUN_LINE: ClassVar[str] = "Dry run: {phases} phases, {epics} epics and {tickets} tickets would be created, and nothing was written."
  CREATED_LINE: ClassVar[str] = "Created {created} items, {existing} already there, {linked} links made."
  BOARD_LINE: ClassVar[str] = "Board: {url}"
  CREDENTIALS_ACTION: ClassVar[str] = "Set the credential of {adapter} with hscaffold credentials set."
  def __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None) -> None
    Attributes: dry_run: bool; adapter: Optional[ProjectToolAdapter] (when None, built in create() with AdapterLookup().project_tool(config) of hscaffold.extension.adapter.lookup.lookup); outline: BoardOutline (new BoardOutline(root) when None); board_file: BoardFile (new BoardFile(root) when None); created: int = 0; existing: int = 0; linked: int = 0.
  def create(self) -> ExitCode  (sync; ExitCode from hscaffold.core.exception.enums)
    The steps, in order:
    1. config = self.harness().
    2. When config.project_management.tool is ProjectManagementTool.NONE, print NO_TOOL_LINE (LineKind.INFORMATION) and return ExitCode.SUCCESS. No adapter call is made and nothing is read or written.
    3. Call adapter.check_access(). SEProjectToolUnauthorizedError raises SEBoardCreationToolRefused, whose action is CREDENTIALS_ACTION with the adapter's ID. Any other SEProjectToolError raises SEBoardCreationToolFailed. No secret is printed.
    4. records = outline.records(), which may raise SEBoardCreationRoadmapMissing or SEBoardCreationRoadmapMalformed. Then register = board_file.read(). The missing records are those that register.find() does not hold, and existing = the count of the others.
    5. With dry_run, print DRY_RUN_LINE with the counts per kind of the missing records and return ExitCode.SUCCESS. There is no write call (no ensure_project, ensure_milestone, create_item, link, move_item, update_item, close_item, ensure_labels, assign or remove_label) and no file is written.
    6. Call adapter.ensure_project(). A Degradation is printed as LineKind.WARNING and the run goes on.
    7. For each missing record, in outline order:
       - for a phase, when PmCapability.MILESTONES is in adapter.CAPABILITIES, call adapter.ensure_milestone(roadmap_id) first;
       - call adapter.create_item(kind, roadmap_id, f"{roadmap_id} {title}", body, [], milestone), where milestone is the record's milestone when the tool has MILESTONES and None otherwise, and body is a plain text built from the record that holds no credential;
       - link a record with a parent through adapter.link(LinkKind.PARENT, child tool_id, parent tool_id);
       - link a ticket through adapter.link(LinkKind.BLOCKED_BY, ticket tool_id, prerequisite tool_id) for each prerequisite already in the register. Each ItemLink adds 1 to linked, and a Degradation is printed as LineKind.WARNING;
       - add the record, with the item's tool_id and url, to the register with added(), write it at once with board_file.write(), and add 1 to created.
       A Degradation returned by create_item, or any SEProjectToolError, stops the loop: the register already written keeps the items created so far, and SEBoardCreationToolFailed is raised from the error, its cause naming the failing operation.
    8. Write register.located(adapter.board_url()), print CREATED_LINE (LineKind.DONE) and BOARD_LINE when the url is not None, then return ExitCode.SUCCESS.
    Raises: SEBoardConfigRefused, SEBoardModuleOff, SEBoardCreationToolRefused, SEBoardCreationToolFailed, SEBoardCreationRoadmapMissing, SEBoardCreationRoadmapMalformed, SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable.

Modules this flow uses:
- hscaffold.module.board.board.outline.outline.BoardOutline(root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None), with records() -> List[BoardRecord]. For SampleRoadmap the order is P1, P2, E1.1, E1.2, E2.1, T1.01, T1.02, T1.03, T1.04, T2.01, T2.02.
- hscaffold.module.board.board.file.file.BoardFile(root: Path, logger: Optional[Logger] = None), with PATH = ".hscaffold/board.json", path() -> Path, read() -> BoardRegister and write(register: BoardRegister) -> None.
- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone.
- hscaffold.model.module.board.register.register.BoardRegister: url and items, with find(roadmap_id) -> Optional[BoardRecord], added(record) -> BoardRegister and located(url) -> BoardRegister.
- hscaffold.module.board.board.exception: SEBoardCreationError, SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable, SEBoardCreationRoadmapMalformed, SEBoardCreationRoadmapMissing, SEBoardCreationToolFailed and SEBoardCreationToolRefused, each built with (cause, action).
- hscaffold.extension.adapter.pm.tool.ProjectToolAdapter(project: Optional[ProjectManagementConfig] = None, mapping: Optional[ColumnMapping] = None, logger: Optional[Logger] = None), with its abstract operations; BoardItem, ItemLink, ProjectBoard, AccessCheck and Degradation from hscaffold.model.extension.adapter.pm.*; BoardItemKind, LinkKind and PmCapability from hscaffold.model.extension.adapter.pm.enums; SEProjectToolError and its subclasses from hscaffold.model.extension.adapter.pm.exception.

Test helper `tests/module/board/board/creation/stand_in_tool.py`:
class StandInTool(ProjectToolAdapter): ID "stand-in", DISPLAY_NAME "Stand-in", CAPABILITIES with every PmCapability.
  __init__(self, fail_on_create: Optional[int] = None, refuse_access: bool = False, token: str = "stand-in-secret-token")
  Attributes:
  - items: Dict[str, BoardItem], by roadmap id; tool ids are "#1", "#2" and so on, in creation order;
  - writes: List[str], the names of the write operations called;
  - links: List[Tuple[LinkKind, str, str]].
  Behaviour: create_item returns the existing item when the roadmap id is known. The n-th create_item raises SEProjectToolRefusedError when n == fail_on_create. check_access raises SEProjectToolUnauthorizedError when refuse_access is set. board_url returns "https://stand-in.example/board".

### <a id="k06"></a>K06: Tests of the hscaffold board create command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/command/board/test_create.py`

**Done when:** The file exists. `uv run ruff check tests/command/board/test_create.py` passes. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/command/board/test_create.py -n 2` fails only because `board create` is not registered yet.

**Brief:**

Write the command-level tests of `hscaffold board create [--dry-run]`. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) ('Commands and configuration', alternative flows 5a and 6a) and [REQ-T04-06](docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md); AGENT.md's top section on commands (Typer only in `command/`, no logic in a command class). Use the fixtures of `tests/command/board/conftest.py` as they are, never changing that file. `repository` is a Git sample with `harness.yaml` whose `project-management.tool` is `none`, and `invoke` runs the Typer application with `CliRunner`. Look at `tests/command/board/test_release.py` for the style. One `TestCreateCommand` class, named as sentences:
- `hscaffold board --help` lists `create`;
- `hscaffold board create --help` shows `--dry-run`;
- with tool `none`, `board create` exits 0, prints a line holding "roadmap stays in files", and writes no `.hscaffold/board.json`;
- with tool `none`, `board create --dry-run` exits 0;
- without `harness.yaml`, `board create` exits non-zero.

The command does not exist yet.

Interface (the tests and the code meet on it): Module `hscaffold.command.board.create` (file `src/hscaffold/command/board/create.py`):

class CreateCommand(LifecycleCommand): LifecycleCommand is from hscaffold.command.lifecycle.lifecycle. The command class of `hscaffold board create`, which holds no logic.
  NAME: ClassVar[str] = "create"
  HELP: ClassVar[str] = "Create the board of the roadmap on the project-management tool, each item once."
  DRY_RUN_HELP: ClassVar[str] = "Print how many items would be created, and write nothing."
  def __init__(self, logger: Optional[Logger] = None) -> None
  def callback(self) -> Callable[..., None]: returns the bound create method.
  def register(self, app: typer.Typer) -> None: app.command(name=NAME, help=HELP)(self.create).
  def create(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option("--dry-run", help=CreateCommand.DRY_RUN_HELP)] = False) -> None
    Body: code = BoardCreation(self._roots().project, dry_run).create(), then self._leave(ctx, code).

Module `hscaffold.command.board.board`: class BoardCommand gains the attribute create: CreateCommand, built in __init__ with CreateCommand(), and register() calls self.create.register(group) beside self.branches.register(group). Everything else is unchanged.

Used module: `hscaffold.module.board.board.creation.creation.BoardCreation(root: Path, dry_run: bool = False, console=None, adapter=None, outline=None, board_file=None, logger=None)`, whose create() -> ExitCode returns ExitCode.SUCCESS and prints "No project-management tool is set: the roadmap stays in files only." when project-management.tool is none. Its SEBoardError errors carry an EXIT_CODE that LifecycleCommand turns into the exit code.

### <a id="k07"></a>K07: BoardRecord and BoardRegister models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K10](#k10), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/record/__init__.py`
- `src/hscaffold/model/module/board/record/record.py`
- `src/hscaffold/model/module/board/record/exception/__init__.py`
- `src/hscaffold/model/module/board/record/exception/board_record_exceptions.py`
- `src/hscaffold/model/module/board/register/__init__.py`
- `src/hscaffold/model/module/board/register/register.py`
- `src/hscaffold/model/module/board/register/exception/__init__.py`
- `src/hscaffold/model/module/board/register/exception/board_register_exceptions.py`

**Done when:** `uv run pytest tests/model/module/board/record tests/model/module/board/register -n 2` passes. So do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/board` and `uv run mypy src/hscaffold/model/module/board`.

**Brief:**

Build the two Pydantic models of the tracked board file and their grouped exceptions, so that K01's tests pass. Specifications: [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) and [BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md): the tracked record holds nothing that changes at a move. Follow AGENT.md 'Models (D37)', 'Pydantic models', 'Exceptions' and 'Data names (D38)':
- every field has `Field(description=...)` and a `validate_<field>` `mode="before"` validator, without `@classmethod`, that raises its own exception;
- `None` becomes the default;
- strings are stripped and empty ones refused;
- the models never log and import only `hscaffold.model` and `hscaffold.core.exception`;
- the exception files start with their `SEInvalid<Model>Exception` base, then the others sorted by name, and are re-exported by `exception/__init__.py` in a sorted `__all__`.

Model the kebab-case alias configuration on `src/hscaffold/model/module/board/release/record/record.py`. The `__init__.py` files of `record/` and `register/` stay empty but for `from __future__ import annotations`. Tests: `tests/model/module/board/record/test_record.py` and `tests/model/module/board/register/test_register.py` (K01).

Interface (the tests and the code meet on it): Module `hscaffold.model.module.board.record.record` (file `src/hscaffold/model/module/board/record/record.py`):

class BoardRecord(BaseModel): the tracked record of one board item (E-F6-01).
  model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True)
  ROADMAP_ID_PATTERN: ClassVar[str] = r"^(P\d+|E\d+\.\d+|T\d+\.\d{2})$"
  roadmap_id: str  (alias "roadmap-id", required; stripped, must match ROADMAP_ID_PATTERN, else SEBoardRecordInvalidRoadmapId)
  kind: BoardItemKind  (required; a BoardItemKind or its value, else SEBoardRecordInvalidKind; BoardItemKind from hscaffold.model.extension.adapter.pm.enums)
  title: str  (required; stripped, non-empty string, else SEBoardRecordInvalidTitle)
  tool_id: Optional[str] = None  (alias "tool-id"; None or a stripped non-empty string, else SEBoardRecordInvalidToolId)
  url: Optional[str] = None  (None or a stripped non-empty string, else SEBoardRecordInvalidUrl)
  parent: Optional[str] = None  (None or a roadmap id matching ROADMAP_ID_PATTERN, else SEBoardRecordInvalidParent)
  blocked_by: List[str] = []  (alias "blocked-by"; None becomes []; a list of ticket ids matching r"^T\d+\.\d{2}$", else SEBoardRecordInvalidBlockedBy)
  milestone: Optional[str] = None  (None or a stripped non-empty string, else SEBoardRecordInvalidMilestone)
  @model_validator(mode="after") validate_consistency(self) -> BoardRecord:
    - the kind matches the id prefix (P phase, E epic, T ticket), else SEBoardRecordKindMismatch
    - a phase has no parent, an epic's parent is a P id, a ticket's parent is an E id, else SEBoardRecordParentMismatch
    - blocked_by is non-empty only on a ticket, else SEBoardRecordBlockedByMismatch

Package `hscaffold.model.module.board.record.exception` (file `exception/board_record_exceptions.py`, re-exported by `exception/__init__.py` in a sorted __all__), each built with (cause: str, action: str):
  SEInvalidBoardRecordException(SEInvalidModelException)  (SEInvalidModelException from hscaffold.core.exception)
  SEBoardRecordBlockedByMismatch, SEBoardRecordInvalidBlockedBy, SEBoardRecordInvalidKind, SEBoardRecordInvalidMilestone, SEBoardRecordInvalidParent, SEBoardRecordInvalidRoadmapId, SEBoardRecordInvalidTitle, SEBoardRecordInvalidToolId, SEBoardRecordInvalidUrl, SEBoardRecordKindMismatch, SEBoardRecordParentMismatch: each subclasses SEInvalidBoardRecordException

Module `hscaffold.model.module.board.register.register` (file `src/hscaffold/model/module/board/register/register.py`):

class BoardRegister(BaseModel): the content of the tracked board file `.hscaffold/board.json`.
  model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True)
  url: Optional[str] = None  (the board's address; None or a stripped non-empty string, else SEBoardRegisterInvalidUrl)
  items: List[BoardRecord] = []  (None becomes []; a list of BoardRecord or their mappings, else SEBoardRegisterInvalidItems; a bad item raises its own SEBoardRecord* exception)
  @model_validator(mode="after") validate_items(self) -> BoardRegister:
    - two items with the same roadmap_id raise SEBoardRegisterDuplicateItem
    - an item whose tool_id is None raises SEBoardRegisterItemWithoutToolId
  def find(self, roadmap_id: str) -> Optional[BoardRecord]: the item with that roadmap id, or None
  def added(self, record: BoardRecord) -> BoardRegister: a new validated register with the record appended at the end; the same rules apply (SEBoardRegisterDuplicateItem, SEBoardRegisterItemWithoutToolId)
  def located(self, url: Optional[str]) -> BoardRegister: a new validated register whose url is replaced

Package `hscaffold.model.module.board.register.exception` (file `exception/board_register_exceptions.py`, re-exported by `exception/__init__.py` in a sorted __all__), each built with (cause: str, action: str):
  SEInvalidBoardRegisterException(SEInvalidModelException)
  SEBoardRegisterDuplicateItem, SEBoardRegisterInvalidItems, SEBoardRegisterInvalidUrl, SEBoardRegisterItemWithoutToolId: each subclasses SEInvalidBoardRegisterException

Serialised form: model_dump(mode="json", by_alias=True) gives the keys roadmap-id, kind, title, tool-id, url, parent, blocked-by, milestone for a record, and url, items for a register.

### <a id="k08"></a>K08: SEBoardCreation error family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/board/__init__.py`
- `src/hscaffold/module/board/board/exception/__init__.py`
- `src/hscaffold/module/board/board/exception/board_creation_errors.py`

**Done when:** `uv run pytest tests/module/board/board/exception -n 2` passes. So do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/board` and `uv run mypy src/hscaffold/module/board/board`.

**Brief:**

Create the package `src/hscaffold/module/board/board/` (an `__init__.py` holding only `from __future__ import annotations`). Add its error family, so that K04's tests pass. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), error flows 2a, 3b, 3c, 6c and 8a. Follow AGENT.md 'Exceptions' and the existing `src/hscaffold/module/board/exception/board_errors.py`, which you read for the shape:
- one family per file, base first, then the others sorted by name;
- each class has a docstring `Raised when ...` with `EXIT_CODE` under `Attributes:`;
- the package `__init__.py` re-exports the seven names in a sorted `__all__`.

Tests: `tests/module/board/board/exception/test_board_creation_errors.py` (K04).

Interface (the tests and the code meet on it): Package `hscaffold.module.board.board.exception` (file `src/hscaffold/module/board/board/exception/board_creation_errors.py`, re-exported by `exception/__init__.py` in a sorted __all__ of the seven names).

Each error is built with SEError's own constructor (cause: str, action: str):
  class SEBoardCreationError(SEBoardError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. The base of every error of `hscaffold board create`. SEBoardError is from hscaffold.module.board.exception, ExitCode from hscaffold.core.exception.enums.
  class SEBoardCreationFileInvalid(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tracked board file cannot be read or validated.
  class SEBoardCreationFileUnwritable(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tracked board file cannot be written.
  class SEBoardCreationRoadmapMalformed(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. A page or the graph is malformed.
  class SEBoardCreationRoadmapMissing(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. The roadmap has no phase page.
  class SEBoardCreationToolFailed(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tool failed or refused a call midway.
  class SEBoardCreationToolRefused(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. The credentials are missing or refused.

### <a id="k09"></a>K09: BoardOutline: the roadmap's phases, epics and tickets as records

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K07](#k07), [K08](#k08) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/board/outline/__init__.py`
- `src/hscaffold/module/board/board/outline/outline.py`

**Done when:** `uv run pytest tests/module/board/board/outline -n 2` passes. So do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/board` and `uv run mypy src/hscaffold/module/board/board`.

**Brief:**

Build `BoardOutline`, which reads the roadmap through the existing `Roadmap` reader. Use `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` and its `rows()`, never a parser of your own. It returns the ordered board records of every phase, epic and ticket, so that K02's tests pass. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) (step 3, error flows 3b and 3c), [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) and [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md). Layout: [repository layout](docs/specs/03-technical/repository-layout.md). A module may import another module's class, as `module/spec/` does with `module/ticket/`. Follow AGENT.md:
- class layout with the two banners;
- a Google docstring on every method;
- the logger stored by the class itself;
- `DEBUG` for steps and `INFO` for the count read;
- an `ERROR` log just before each `raise`, keeping the cause with `from error`;
- patterns as `ClassVar`s, nothing at module level, no `|` unions.

Tests: `tests/module/board/board/outline/test_outline.py`, with the helper `tests/module/board/board/sample_roadmap.py` (K02).

Interface (the tests and the code meet on it): Test helper `tests/module/board/board/sample_roadmap.py`:

class SampleRoadmap:
  def write(self, root: Path, unknown_prerequisite: bool = False, orphan_ticket: bool = False) -> Path
    Writes, under root / "docs/specs/00-vision/roadmap/phases", two phase pages and gantt/ticket-graph.json, and returns that phases folder.
    - 01-p1-foundations.md has the H1 "# 🛣️ P1: Foundations", epics E1.1 Setup (tickets T1.01 to T1.02) and E1.2 Config (tickets T1.03, T1.04), and sprint S1 with the rows T1.01 Repository, T1.02 Settings, T1.03 Loader, T1.04 Checks.
    - 02-p2-delivery.md has the H1 "# 🛣️ P2: Delivery", epic E2.1 Ship (tickets T2.01 to T2.02), and sprint S2 with the rows T2.01 Package, T2.02 Release.
    - The prerequisites are T1.01 none, T1.02 [T1.01], T1.03 none, T1.04 [T1.03], T2.01 [T1.02, T1.04], T2.02 [T2.01].
    - unknown_prerequisite adds "T9.99" to the prerequisites of T2.02.
    - orphan_ticket adds a row T2.03 Orphan in sprint S2 that no epic lists, with a graph entry with no prerequisite.

Module `hscaffold.model.module.board.record.record` (built by K07):
class BoardRecord(BaseModel), with fields roadmap_id: str, kind: BoardItemKind, title: str, tool_id: Optional[str] = None, url: Optional[str] = None, parent: Optional[str] = None, blocked_by: List[str] = [], milestone: Optional[str] = None. It is frozen, with extra keys forbidden and kebab-case aliases.

Module `hscaffold.module.board.board.exception` (built by K08, re-exported from `board_creation_errors.py`): SEBoardCreationError(SEBoardError), SEBoardCreationRoadmapMalformed(SEBoardCreationError) with EXIT_CODE ExitCode.USAGE, and SEBoardCreationRoadmapMissing(SEBoardCreationError) with EXIT_CODE ExitCode.USAGE. Each is built with (cause: str, action: str).

Module `hscaffold.module.board.board.outline.outline` (file `src/hscaffold/module/board/board/outline/outline.py`):

class BoardOutline:
  def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None  (Roadmap from hscaffold.module.ticket.opening.roadmap.roadmap; a new Roadmap(root) when None)
  def records(self) -> List[BoardRecord]
    Returns, with tool_id and url None:
    - one phase record per phase number met in the ticket rows: roadmap_id "P&lt;n>", kind PHASE, title the row's phase_title without its leading "P&lt;n>: ", parent None, milestone "P&lt;n>";
    - one epic record per epic: roadmap_id and title split from the row's epic ("E1.1 Setup" gives E1.1 and Setup), kind EPIC, parent "P&lt;n>", milestone "P&lt;n>";
    - one ticket record per row: roadmap_id the row id, kind TICKET, title the row title, parent its epic id, blocked_by its prerequisites in graph order, milestone "P&lt;n>".
    The order is every phase by number, then every epic by its two numbers, then every ticket by phase then number. For the sample this gives P1, P2, E1.1, E1.2, E2.1, T1.01, T1.02, T1.03, T1.04, T2.01, T2.02 (11 records).
    Raises:
    - SEBoardCreationRoadmapMissing when the phases folder holds no *.md page; the cause names Roadmap.PHASES_FOLDER and nothing is read further.
    - SEBoardCreationRoadmapMalformed when a ticket row has no epic, when a prerequisite is no ticket row, or when Roadmap raises SETicketRoadmapUnreadable (a page or the graph unreadable, or a row missing from the graph). The cause lists each fault with its page or the graph file.

### <a id="k10"></a>K10: BoardFile: read and write .hscaffold/board.json

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K07](#k07), [K08](#k08) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/board/file/__init__.py`
- `src/hscaffold/module/board/board/file/file.py`

**Done when:** `uv run pytest tests/module/board/board/file -n 2` passes. So do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/board` and `uv run mypy src/hscaffold/module/board/board`.

**Brief:**

Build `BoardFile`, the one class that reads and writes the tracked board file, so that K03's tests pass. Specifications:
- [📝 UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md): 'Files written' and error flow 8a.
- [🗃️ E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md): 'Where it is stored' and 'Format and validation'.
- [📏 BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md).
- The [platforms](docs/specs/05-non-functional/platforms.md) and [security](docs/specs/05-non-functional/security.md) budgets: the bytes are identical on Windows, macOS and Linux, and no content or secret is logged.

Follow AGENT.md: one class per entity, so reading and writing are methods of `BoardFile`. Open files with `encoding="utf-8"` and `newline="\n"` on writing. Use the two banners and Google docstrings. Log `ERROR` just before each raise with only the path and `type(error).__name__`, and keep the cause with `from error`. Keep constants as `ClassVar`s. Tests: `tests/module/board/board/file/test_file.py` (K03).

Interface (the tests and the code meet on it): Module `hscaffold.model.module.board.record.record` (built by K07): class BoardRecord(BaseModel), with fields roadmap_id: str (alias "roadmap-id"), kind: BoardItemKind, title: str, tool_id: Optional[str] = None (alias "tool-id"), url: Optional[str] = None, parent: Optional[str] = None, blocked_by: List[str] = [] (alias "blocked-by"), milestone: Optional[str] = None. It is frozen, with extra keys forbidden and validation by alias or by name.

Module `hscaffold.model.module.board.register.register` (built by K07): class BoardRegister(BaseModel), with fields url: Optional[str] = None and items: List[BoardRecord] = [], and the methods find(roadmap_id: str) -> Optional[BoardRecord], added(record: BoardRecord) -> BoardRegister and located(url: Optional[str]) -> BoardRegister. Every item must have a tool_id, and roadmap ids are unique.

Module `hscaffold.module.board.board.exception` (built by K08, from `board_creation_errors.py`): SEBoardCreationFileInvalid(SEBoardCreationError) with EXIT_CODE ExitCode.FAILURE, and SEBoardCreationFileUnwritable(SEBoardCreationError) with EXIT_CODE ExitCode.FAILURE. Each is built with (cause: str, action: str).

Module `hscaffold.module.board.board.file.file` (file `src/hscaffold/module/board/board/file/file.py`):

class BoardFile: reads and writes the tracked board file.
  PATH: ClassVar[str] = ".hscaffold/board.json"
  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  def path(self) -> Path: root / PATH
  def read(self) -> BoardRegister
    A missing file gives BoardRegister(). Otherwise the file is read as UTF-8 and validated with BoardRegister.model_validate(json.loads(text)).
    Raises SEBoardCreationFileInvalid when the file cannot be read, is not JSON, or does not validate. The cause names PATH and the error type, never the content.
  def write(self, register: BoardRegister) -> None
    Creates the parent folder, then writes json.dumps(register.model_dump(mode="json", by_alias=True), indent=2, ensure_ascii=False) + "\n" in UTF-8 with LF line ends on every system (newline="\n").
    Raises SEBoardCreationFileUnwritable on OSError. The cause names PATH.

### <a id="k11"></a>K11: BoardCreation: the flow of hscaffold board create

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K09](#k09), [K10](#k10) | [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/board/creation/__init__.py`
- `src/hscaffold/module/board/board/creation/creation.py`

**Done when:** `uv run pytest tests/module/board -n 2` passes. So do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board` and `uv run mypy src/hscaffold/module/board`.

**Brief:**

Build `BoardCreation`, the flow of `hscaffold board create`, so that K05's tests pass. Specifications:
- [📝 UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md): main flow, alternative flows 5a and 6a, error flows 2a, 3b, 3c, 6c and 8a.
- [📏 BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md): never an item twice.
- [📏 BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md).
- [📏 BR-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) and [REQ-T04-05](docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md). The adapter keeps its own columns: this ticket passes no mapping and moves no card, as the mapping is T6.02's.
- [📌 REQ-T04-06](docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md).
- [🗃️ E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md).
- The [project-management interface](docs/technical/interfaces/pm-tool.md#operations): read `src/hscaffold/extension/adapter/pm/tool.py`.
- The [reliability](docs/specs/05-non-functional/reliability-and-repeatability.md) and [security](docs/specs/05-non-functional/security.md) budgets: a failed run resumes, and no credential is printed, logged or written.

Subclass `BoardFlow` (`src/hscaffold/module/board/flow.py`). Do not hand the logger to `super().__init__`: store it yourself. Print through `self.console.line(LineKind..., text)` (LineKind from `hscaffold.core.terminal.output.theme.enums`), as `src/hscaffold/module/board/branch/prune/prune.py` does. Follow AGENT.md:
- no logic at module level, constants as `ClassVar`s;
- `match`/`case` on enums;
- `DEBUG`, `INFO`, `WARNING` and `ERROR` logs at the right levels, lazy, with an `ERROR` just before each raise;
- `raise ... from error`;
- the message lines rule.

It is a plain flow, not a runnable: no process is started. Tests: `tests/module/board/board/creation/` (K05).

Interface (the tests and the code meet on it): Module `hscaffold.module.board.board.creation.creation` (file `src/hscaffold/module/board/board/creation/creation.py`):

class BoardCreation(BoardFlow): BoardFlow is from hscaffold.module.board.flow; its harness() loads harness.yaml and raises SEBoardConfigRefused or SEBoardModuleOff.
  NO_TOOL_LINE: ClassVar[str] = "No project-management tool is set: the roadmap stays in files only."
  DRY_RUN_LINE: ClassVar[str] = "Dry run: {phases} phases, {epics} epics and {tickets} tickets would be created, and nothing was written."
  CREATED_LINE: ClassVar[str] = "Created {created} items, {existing} already there, {linked} links made."
  BOARD_LINE: ClassVar[str] = "Board: {url}"
  CREDENTIALS_ACTION: ClassVar[str] = "Set the credential of {adapter} with hscaffold credentials set."
  def __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None) -> None
    Attributes: dry_run: bool; adapter: Optional[ProjectToolAdapter] (when None, built in create() with AdapterLookup().project_tool(config) of hscaffold.extension.adapter.lookup.lookup); outline: BoardOutline (new BoardOutline(root) when None); board_file: BoardFile (new BoardFile(root) when None); created: int = 0; existing: int = 0; linked: int = 0.
  def create(self) -> ExitCode  (sync; ExitCode from hscaffold.core.exception.enums)
    The steps, in order:
    1. config = self.harness().
    2. When config.project_management.tool is ProjectManagementTool.NONE, print NO_TOOL_LINE (LineKind.INFORMATION) and return ExitCode.SUCCESS. No adapter call is made and nothing is read or written.
    3. Call adapter.check_access(). SEProjectToolUnauthorizedError raises SEBoardCreationToolRefused, whose action is CREDENTIALS_ACTION with the adapter's ID. Any other SEProjectToolError raises SEBoardCreationToolFailed. No secret is printed.
    4. records = outline.records(), which may raise SEBoardCreationRoadmapMissing or SEBoardCreationRoadmapMalformed. Then register = board_file.read(). The missing records are those that register.find() does not hold, and existing = the count of the others.
    5. With dry_run, print DRY_RUN_LINE with the counts per kind of the missing records and return ExitCode.SUCCESS. There is no write call (no ensure_project, ensure_milestone, create_item, link, move_item, update_item, close_item, ensure_labels, assign or remove_label) and no file is written.
    6. Call adapter.ensure_project(). A Degradation is printed as LineKind.WARNING and the run goes on.
    7. For each missing record, in outline order:
       - for a phase, when PmCapability.MILESTONES is in adapter.CAPABILITIES, call adapter.ensure_milestone(roadmap_id) first;
       - call adapter.create_item(kind, roadmap_id, f"{roadmap_id} {title}", body, [], milestone), where milestone is the record's milestone when the tool has MILESTONES and None otherwise, and body is a plain text built from the record that holds no credential;
       - link a record with a parent through adapter.link(LinkKind.PARENT, child tool_id, parent tool_id);
       - link a ticket through adapter.link(LinkKind.BLOCKED_BY, ticket tool_id, prerequisite tool_id) for each prerequisite already in the register. Each ItemLink adds 1 to linked, and a Degradation is printed as LineKind.WARNING;
       - add the record, with the item's tool_id and url, to the register with added(), write it at once with board_file.write(), and add 1 to created.
       A Degradation returned by create_item, or any SEProjectToolError, stops the loop: the register already written keeps the items created so far, and SEBoardCreationToolFailed is raised from the error, its cause naming the failing operation.
    8. Write register.located(adapter.board_url()), print CREATED_LINE (LineKind.DONE) and BOARD_LINE when the url is not None, then return ExitCode.SUCCESS.
    Raises: SEBoardConfigRefused, SEBoardModuleOff, SEBoardCreationToolRefused, SEBoardCreationToolFailed, SEBoardCreationRoadmapMissing, SEBoardCreationRoadmapMalformed, SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable.

Modules this flow uses:
- hscaffold.module.board.board.outline.outline.BoardOutline(root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None), with records() -> List[BoardRecord]. For SampleRoadmap the order is P1, P2, E1.1, E1.2, E2.1, T1.01, T1.02, T1.03, T1.04, T2.01, T2.02.
- hscaffold.module.board.board.file.file.BoardFile(root: Path, logger: Optional[Logger] = None), with PATH = ".hscaffold/board.json", path() -> Path, read() -> BoardRegister and write(register: BoardRegister) -> None.
- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone.
- hscaffold.model.module.board.register.register.BoardRegister: url and items, with find(roadmap_id) -> Optional[BoardRecord], added(record) -> BoardRegister and located(url) -> BoardRegister.
- hscaffold.module.board.board.exception: SEBoardCreationError, SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable, SEBoardCreationRoadmapMalformed, SEBoardCreationRoadmapMissing, SEBoardCreationToolFailed and SEBoardCreationToolRefused, each built with (cause, action).
- hscaffold.extension.adapter.pm.tool.ProjectToolAdapter(project: Optional[ProjectManagementConfig] = None, mapping: Optional[ColumnMapping] = None, logger: Optional[Logger] = None), with its abstract operations; BoardItem, ItemLink, ProjectBoard, AccessCheck and Degradation from hscaffold.model.extension.adapter.pm.*; BoardItemKind, LinkKind and PmCapability from hscaffold.model.extension.adapter.pm.enums; SEProjectToolError and its subclasses from hscaffold.model.extension.adapter.pm.exception.

Test helper `tests/module/board/board/creation/stand_in_tool.py`:
class StandInTool(ProjectToolAdapter): ID "stand-in", DISPLAY_NAME "Stand-in", CAPABILITIES with every PmCapability.
  __init__(self, fail_on_create: Optional[int] = None, refuse_access: bool = False, token: str = "stand-in-secret-token")
  Attributes:
  - items: Dict[str, BoardItem], by roadmap id; tool ids are "#1", "#2" and so on, in creation order;
  - writes: List[str], the names of the write operations called;
  - links: List[Tuple[LinkKind, str, str]].
  Behaviour: create_item returns the existing item when the roadmap id is known. The n-th create_item raises SEProjectToolRefusedError when n == fail_on_create. check_access raises SEProjectToolUnauthorizedError when refuse_access is set. board_url returns "https://stand-in.example/board".

### <a id="k12"></a>K12: CreateCommand and its registration in the board group

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K11](#k11) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/board/create.py`
- `src/hscaffold/command/board/board.py`

**Done when:** `uv run pytest tests/command/board -n 2` passes. So do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/command/board` and `uv run mypy src/hscaffold/command/board`. `uv run hscaffold board --help` lists `create`.

**Brief:**

Add `hscaffold board create [--dry-run]`, so that K06's tests pass. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) ('Commands and configuration') and [REQ-T04-06](docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md). Layout: [repository layout](docs/specs/03-technical/repository-layout.md). Write `src/hscaffold/command/board/create.py` on the model of `src/hscaffold/command/board/release.py`. AGENT.md's top section applies:
- Typer only in `command/`;
- a command class holds no logic: no branch, loop, `try`, `with` or comprehension;
- nothing reads `sys.argv`.

In `src/hscaffold/command/board/board.py`, build `CreateCommand()` in `BoardCommand.__init__`, list it under `Attributes:`, and register it in the `board` group in `register()`. Change nothing else there.

Interface (the tests and the code meet on it): Module `hscaffold.command.board.create` (file `src/hscaffold/command/board/create.py`):

class CreateCommand(LifecycleCommand): LifecycleCommand is from hscaffold.command.lifecycle.lifecycle. The command class of `hscaffold board create`, which holds no logic.
  NAME: ClassVar[str] = "create"
  HELP: ClassVar[str] = "Create the board of the roadmap on the project-management tool, each item once."
  DRY_RUN_HELP: ClassVar[str] = "Print how many items would be created, and write nothing."
  def __init__(self, logger: Optional[Logger] = None) -> None
  def callback(self) -> Callable[..., None]: returns the bound create method.
  def register(self, app: typer.Typer) -> None: app.command(name=NAME, help=HELP)(self.create).
  def create(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option("--dry-run", help=CreateCommand.DRY_RUN_HELP)] = False) -> None
    Body: code = BoardCreation(self._roots().project, dry_run).create(), then self._leave(ctx, code).

Module `hscaffold.command.board.board`: class BoardCommand gains the attribute create: CreateCommand, built in __init__ with CreateCommand(), and register() calls self.create.register(group) beside self.branches.register(group). Everything else is unchanged.

Used module: `hscaffold.module.board.board.creation.creation.BoardCreation(root: Path, dry_run: bool = False, console=None, adapter=None, outline=None, board_file=None, logger=None)`, whose create() -> ExitCode returns ExitCode.SUCCESS and prints "No project-management tool is set: the roadmap stays in files only." when project-management.tool is none. Its SEBoardError errors carry an EXIT_CODE that LifecycleCommand turns into the exit code.

### <a id="k13"></a>K13: READMEs of module/board, model/module/board and command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K07](#k07), [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`
- `src/hscaffold/model/module/board/README.md`
- `src/hscaffold/command/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` each print nothing.

**Brief:**

Update the READMEs of the three folders whose code this ticket changes (TKT-29), in the shape of the `readme` skill (`.claude/skills/readme/`).
- `src/hscaffold/module/board/README.md`:
  - move T6.01 from 'What the roadmap will deliver' to 'What is built', with its real paths `board/outline/`, `board/file/`, `board/creation/` and `board/exception/`, and `command/board/create.py`;
  - add a section on how `board create` works: the steps of `BoardCreation`, phases then epics then tickets, each item recorded at once in `.hscaffold/board.json` so that a failed run resumes and never creates twice, `--dry-run`, and the 'no tool' case;
  - extend the Mermaid flowchart and the class diagram;
  - update the Structure tree and the Testing section, `tests/module/board/board/`;
  - say plainly that the column mapping, the first column and the local cache are T6.02's.
- `src/hscaffold/model/module/board/README.md`: add `record/` (`BoardRecord`) and `register/` (`BoardRegister`), their fields with their kebab-case keys, and their exceptions.
- `src/hscaffold/command/README.md`: add `hscaffold board create [--dry-run]` and `command/board/create.py`.

No graph is drawn, and no `.graphify/` folder is touched (TKT-29, TKT-16). Every link is relative and works. Specifications to link: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), [REQ-T04-06](docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md) and [the project-management interface](docs/technical/interfaces/pm-tool.md). Write in plain British English, with no em dash. `src/hscaffold/command/README.md` is held by the open ticket T6.08, so this ticket starts only once T6.08 is done.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the BoardRecord and BoardRegister models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/board/record/test_record.py",
      "tests/model/module/board/register/test_register.py"
    ],
    "brief": "Write the tests of the two new Pydantic models of the tracked board file. `BoardRecord` is one board item's record (E-F6-01). `BoardRegister` is the whole content of `.hscaffold/board.json`. Specifications: [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) (fields and their rules, 'Format and validation'), [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) (one item per roadmap id) and [BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md): the tracked record holds nothing that changes at a move, so it has no column, closed flag or assignee. Follow AGENT.md 'Tests': one `TestBoardRecord` class in `test_record.py` and one `TestBoardRegister` class in `test_register.py`. Each class has the six model tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrised, asserting each specific exception), `test_rejects_unknown_keys` and `test_round_trip`. The round trip goes through `model_dump(mode=\"json\", by_alias=True)`, and the test asserts the kebab-case keys `roadmap-id`, `tool-id` and `blocked-by` (D38). Add sentence-named tests for the cross-field rules: a kind that does not match its id, a parent of the wrong kind, blocked-by on a non-ticket, a duplicate roadmap id in a register, an item without tool-id in a register, and that `added` and `located` return new registers and leave the original unchanged. Use only the interface below. The modules do not exist yet, so the tests fail on import until K07 lands. No `__init__.py`, no mocks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.board.record.record` (file `src/hscaffold/model/module/board/record/record.py`):\n\nclass BoardRecord(BaseModel): the tracked record of one board item (E-F6-01).\n  model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True)\n  ROADMAP_ID_PATTERN: ClassVar[str] = r\"^(P\\d+|E\\d+\\.\\d+|T\\d+\\.\\d{2})$\"\n  roadmap_id: str  (alias \"roadmap-id\", required; stripped, must match ROADMAP_ID_PATTERN, else SEBoardRecordInvalidRoadmapId)\n  kind: BoardItemKind  (required; a BoardItemKind or its value, else SEBoardRecordInvalidKind; BoardItemKind from hscaffold.model.extension.adapter.pm.enums)\n  title: str  (required; stripped, non-empty string, else SEBoardRecordInvalidTitle)\n  tool_id: Optional[str] = None  (alias \"tool-id\"; None or a stripped non-empty string, else SEBoardRecordInvalidToolId)\n  url: Optional[str] = None  (None or a stripped non-empty string, else SEBoardRecordInvalidUrl)\n  parent: Optional[str] = None  (None or a roadmap id matching ROADMAP_ID_PATTERN, else SEBoardRecordInvalidParent)\n  blocked_by: List[str] = []  (alias \"blocked-by\"; None becomes []; a list of ticket ids matching r\"^T\\d+\\.\\d{2}$\", else SEBoardRecordInvalidBlockedBy)\n  milestone: Optional[str] = None  (None or a stripped non-empty string, else SEBoardRecordInvalidMilestone)\n  @model_validator(mode=\"after\") validate_consistency(self) -> BoardRecord:\n    - the kind matches the id prefix (P phase, E epic, T ticket), else SEBoardRecordKindMismatch\n    - a phase has no parent, an epic's parent is a P id, a ticket's parent is an E id, else SEBoardRecordParentMismatch\n    - blocked_by is non-empty only on a ticket, else SEBoardRecordBlockedByMismatch\n\nPackage `hscaffold.model.module.board.record.exception` (file `exception/board_record_exceptions.py`, re-exported by `exception/__init__.py` in a sorted __all__), each built with (cause: str, action: str):\n  SEInvalidBoardRecordException(SEInvalidModelException)  (SEInvalidModelException from hscaffold.core.exception)\n  SEBoardRecordBlockedByMismatch, SEBoardRecordInvalidBlockedBy, SEBoardRecordInvalidKind, SEBoardRecordInvalidMilestone, SEBoardRecordInvalidParent, SEBoardRecordInvalidRoadmapId, SEBoardRecordInvalidTitle, SEBoardRecordInvalidToolId, SEBoardRecordInvalidUrl, SEBoardRecordKindMismatch, SEBoardRecordParentMismatch: each subclasses SEInvalidBoardRecordException\n\nModule `hscaffold.model.module.board.register.register` (file `src/hscaffold/model/module/board/register/register.py`):\n\nclass BoardRegister(BaseModel): the content of the tracked board file `.hscaffold/board.json`.\n  model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True)\n  url: Optional[str] = None  (the board's address; None or a stripped non-empty string, else SEBoardRegisterInvalidUrl)\n  items: List[BoardRecord] = []  (None becomes []; a list of BoardRecord or their mappings, else SEBoardRegisterInvalidItems; a bad item raises its own SEBoardRecord* exception)\n  @model_validator(mode=\"after\") validate_items(self) -> BoardRegister:\n    - two items with the same roadmap_id raise SEBoardRegisterDuplicateItem\n    - an item whose tool_id is None raises SEBoardRegisterItemWithoutToolId\n  def find(self, roadmap_id: str) -> Optional[BoardRecord]: the item with that roadmap id, or None\n  def added(self, record: BoardRecord) -> BoardRegister: a new validated register with the record appended at the end; the same rules apply (SEBoardRegisterDuplicateItem, SEBoardRegisterItemWithoutToolId)\n  def located(self, url: Optional[str]) -> BoardRegister: a new validated register whose url is replaced\n\nPackage `hscaffold.model.module.board.register.exception` (file `exception/board_register_exceptions.py`, re-exported by `exception/__init__.py` in a sorted __all__), each built with (cause: str, action: str):\n  SEInvalidBoardRegisterException(SEInvalidModelException)\n  SEBoardRegisterDuplicateItem, SEBoardRegisterInvalidItems, SEBoardRegisterInvalidUrl, SEBoardRegisterItemWithoutToolId: each subclasses SEInvalidBoardRegisterException\n\nSerialised form: model_dump(mode=\"json\", by_alias=True) gives the keys roadmap-id, kind, title, tool-id, url, parent, blocked-by, milestone for a record, and url, items for a register.",
    "done_when": "Both files exist with one Test class each. `uv run ruff check tests/model/module/board/record tests/model/module/board/register` passes. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/model/module/board/record tests/model/module/board/register -n 2` fails only because `hscaffold.model.module.board.record` and `hscaffold.model.module.board.register` are not built yet.",
    "interface": "Module `hscaffold.model.module.board.record.record` (file `src/hscaffold/model/module/board/record/record.py`):\n\nclass BoardRecord(BaseModel): the tracked record of one board item (E-F6-01).\n  model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True)\n  ROADMAP_ID_PATTERN: ClassVar[str] = r\"^(P\\d+|E\\d+\\.\\d+|T\\d+\\.\\d{2})$\"\n  roadmap_id: str  (alias \"roadmap-id\", required; stripped, must match ROADMAP_ID_PATTERN, else SEBoardRecordInvalidRoadmapId)\n  kind: BoardItemKind  (required; a BoardItemKind or its value, else SEBoardRecordInvalidKind; BoardItemKind from hscaffold.model.extension.adapter.pm.enums)\n  title: str  (required; stripped, non-empty string, else SEBoardRecordInvalidTitle)\n  tool_id: Optional[str] = None  (alias \"tool-id\"; None or a stripped non-empty string, else SEBoardRecordInvalidToolId)\n  url: Optional[str] = None  (None or a stripped non-empty string, else SEBoardRecordInvalidUrl)\n  parent: Optional[str] = None  (None or a roadmap id matching ROADMAP_ID_PATTERN, else SEBoardRecordInvalidParent)\n  blocked_by: List[str] = []  (alias \"blocked-by\"; None becomes []; a list of ticket ids matching r\"^T\\d+\\.\\d{2}$\", else SEBoardRecordInvalidBlockedBy)\n  milestone: Optional[str] = None  (None or a stripped non-empty string, else SEBoardRecordInvalidMilestone)\n  @model_validator(mode=\"after\") validate_consistency(self) -> BoardRecord:\n    - the kind matches the id prefix (P phase, E epic, T ticket), else SEBoardRecordKindMismatch\n    - a phase has no parent, an epic's parent is a P id, a ticket's parent is an E id, else SEBoardRecordParentMismatch\n    - blocked_by is non-empty only on a ticket, else SEBoardRecordBlockedByMismatch\n\nPackage `hscaffold.model.module.board.record.exception` (file `exception/board_record_exceptions.py`, re-exported by `exception/__init__.py` in a sorted __all__), each built with (cause: str, action: str):\n  SEInvalidBoardRecordException(SEInvalidModelException)  (SEInvalidModelException from hscaffold.core.exception)\n  SEBoardRecordBlockedByMismatch, SEBoardRecordInvalidBlockedBy, SEBoardRecordInvalidKind, SEBoardRecordInvalidMilestone, SEBoardRecordInvalidParent, SEBoardRecordInvalidRoadmapId, SEBoardRecordInvalidTitle, SEBoardRecordInvalidToolId, SEBoardRecordInvalidUrl, SEBoardRecordKindMismatch, SEBoardRecordParentMismatch: each subclasses SEInvalidBoardRecordException\n\nModule `hscaffold.model.module.board.register.register` (file `src/hscaffold/model/module/board/register/register.py`):\n\nclass BoardRegister(BaseModel): the content of the tracked board file `.hscaffold/board.json`.\n  model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True)\n  url: Optional[str] = None  (the board's address; None or a stripped non-empty string, else SEBoardRegisterInvalidUrl)\n  items: List[BoardRecord] = []  (None becomes []; a list of BoardRecord or their mappings, else SEBoardRegisterInvalidItems; a bad item raises its own SEBoardRecord* exception)\n  @model_validator(mode=\"after\") validate_items(self) -> BoardRegister:\n    - two items with the same roadmap_id raise SEBoardRegisterDuplicateItem\n    - an item whose tool_id is None raises SEBoardRegisterItemWithoutToolId\n  def find(self, roadmap_id: str) -> Optional[BoardRecord]: the item with that roadmap id, or None\n  def added(self, record: BoardRecord) -> BoardRegister: a new validated register with the record appended at the end; the same rules apply (SEBoardRegisterDuplicateItem, SEBoardRegisterItemWithoutToolId)\n  def located(self, url: Optional[str]) -> BoardRegister: a new validated register whose url is replaced\n\nPackage `hscaffold.model.module.board.register.exception` (file `exception/board_register_exceptions.py`, re-exported by `exception/__init__.py` in a sorted __all__), each built with (cause: str, action: str):\n  SEInvalidBoardRegisterException(SEInvalidModelException)\n  SEBoardRegisterDuplicateItem, SEBoardRegisterInvalidItems, SEBoardRegisterInvalidUrl, SEBoardRegisterItemWithoutToolId: each subclasses SEInvalidBoardRegisterException\n\nSerialised form: model_dump(mode=\"json\", by_alias=True) gives the keys roadmap-id, kind, title, tool-id, url, parent, blocked-by, milestone for a record, and url, items for a register.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Sample roadmap helper and tests of BoardOutline",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/board/sample_roadmap.py",
      "tests/module/board/board/outline/test_outline.py"
    ],
    "brief": "Write the shared test helper `SampleRoadmap` and the tests of `BoardOutline`. `BoardOutline` turns the roadmap's phase pages and ticket graph into the ordered list of board records: phases first, then epics, then tickets. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) (main flow step 3, error flows 3b and 3c), [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) (2 phases, 3 epics and 6 tickets give 11 items) and [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) (parent, blocked-by and milestone). Read `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` so that the sample pages match its parser exactly: the H1, the epic table of 6 cells with the tickets in cell 5 (`X to Y` ranges allowed), a sprint heading `### <a id=\"s1\"></a>S1: ...`, ticket rows of 4 cells, and `gantt/ticket-graph.json` as `{\"tickets\": {\"T1.01\": {\"deps\": []}}}` under `docs/specs/00-vision/roadmap/phases/`. `SampleRoadmap` lives alone in `sample_roadmap.py`, has no pytest import, and is imported as `from tests.module.board.board.sample_roadmap import SampleRoadmap`. K05's tests, written in the same wave, reuse it through the signature pinned below: keep that signature exactly. Tests in one `TestBoardOutline` class, named as sentences:\n- the sample gives exactly the 11 records, in the pinned order and with the pinned fields;\n- a root with no phase page raises `SEBoardCreationRoadmapMissing`, whose cause names `docs/specs/00-vision/roadmap/phases`;\n- `unknown_prerequisite=True` raises `SEBoardCreationRoadmapMalformed`;\n- `orphan_ticket=True` raises `SEBoardCreationRoadmapMalformed`;\n- the records are identical when read twice.\n\nUse `tmp_path`, no mocks. The modules do not exist yet.\n\nInterface (the tests and the code meet on it): Test helper `tests/module/board/board/sample_roadmap.py`:\n\nclass SampleRoadmap:\n  def write(self, root: Path, unknown_prerequisite: bool = False, orphan_ticket: bool = False) -> Path\n    Writes, under root / \"docs/specs/00-vision/roadmap/phases\", two phase pages and gantt/ticket-graph.json, and returns that phases folder.\n    - 01-p1-foundations.md has the H1 \"# 🛣️ P1: Foundations\", epics E1.1 Setup (tickets T1.01 to T1.02) and E1.2 Config (tickets T1.03, T1.04), and sprint S1 with the rows T1.01 Repository, T1.02 Settings, T1.03 Loader, T1.04 Checks.\n    - 02-p2-delivery.md has the H1 \"# 🛣️ P2: Delivery\", epic E2.1 Ship (tickets T2.01 to T2.02), and sprint S2 with the rows T2.01 Package, T2.02 Release.\n    - The prerequisites are T1.01 none, T1.02 [T1.01], T1.03 none, T1.04 [T1.03], T2.01 [T1.02, T1.04], T2.02 [T2.01].\n    - unknown_prerequisite adds \"T9.99\" to the prerequisites of T2.02.\n    - orphan_ticket adds a row T2.03 Orphan in sprint S2 that no epic lists, with a graph entry with no prerequisite.\n\nModule `hscaffold.model.module.board.record.record` (built by K07):\nclass BoardRecord(BaseModel), with fields roadmap_id: str, kind: BoardItemKind, title: str, tool_id: Optional[str] = None, url: Optional[str] = None, parent: Optional[str] = None, blocked_by: List[str] = [], milestone: Optional[str] = None. It is frozen, with extra keys forbidden and kebab-case aliases.\n\nModule `hscaffold.module.board.board.exception` (built by K08, re-exported from `board_creation_errors.py`): SEBoardCreationError(SEBoardError), SEBoardCreationRoadmapMalformed(SEBoardCreationError) with EXIT_CODE ExitCode.USAGE, and SEBoardCreationRoadmapMissing(SEBoardCreationError) with EXIT_CODE ExitCode.USAGE. Each is built with (cause: str, action: str).\n\nModule `hscaffold.module.board.board.outline.outline` (file `src/hscaffold/module/board/board/outline/outline.py`):\n\nclass BoardOutline:\n  def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None  (Roadmap from hscaffold.module.ticket.opening.roadmap.roadmap; a new Roadmap(root) when None)\n  def records(self) -> List[BoardRecord]\n    Returns, with tool_id and url None:\n    - one phase record per phase number met in the ticket rows: roadmap_id \"P<n>\", kind PHASE, title the row's phase_title without its leading \"P<n>: \", parent None, milestone \"P<n>\";\n    - one epic record per epic: roadmap_id and title split from the row's epic (\"E1.1 Setup\" gives E1.1 and Setup), kind EPIC, parent \"P<n>\", milestone \"P<n>\";\n    - one ticket record per row: roadmap_id the row id, kind TICKET, title the row title, parent its epic id, blocked_by its prerequisites in graph order, milestone \"P<n>\".\n    The order is every phase by number, then every epic by its two numbers, then every ticket by phase then number. For the sample this gives P1, P2, E1.1, E1.2, E2.1, T1.01, T1.02, T1.03, T1.04, T2.01, T2.02 (11 records).\n    Raises:\n    - SEBoardCreationRoadmapMissing when the phases folder holds no *.md page; the cause names Roadmap.PHASES_FOLDER and nothing is read further.\n    - SEBoardCreationRoadmapMalformed when a ticket row has no epic, when a prerequisite is no ticket row, or when Roadmap raises SETicketRoadmapUnreadable (a page or the graph unreadable, or a row missing from the graph). The cause lists each fault with its page or the graph file.",
    "done_when": "The files exist. `uv run ruff check tests/module/board/board/sample_roadmap.py tests/module/board/board/outline` passes. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/board/board/outline -n 2` fails only because `hscaffold.module.board.board.outline` (and its exception package) is not built yet.",
    "interface": "Test helper `tests/module/board/board/sample_roadmap.py`:\n\nclass SampleRoadmap:\n  def write(self, root: Path, unknown_prerequisite: bool = False, orphan_ticket: bool = False) -> Path\n    Writes, under root / \"docs/specs/00-vision/roadmap/phases\", two phase pages and gantt/ticket-graph.json, and returns that phases folder.\n    - 01-p1-foundations.md has the H1 \"# 🛣️ P1: Foundations\", epics E1.1 Setup (tickets T1.01 to T1.02) and E1.2 Config (tickets T1.03, T1.04), and sprint S1 with the rows T1.01 Repository, T1.02 Settings, T1.03 Loader, T1.04 Checks.\n    - 02-p2-delivery.md has the H1 \"# 🛣️ P2: Delivery\", epic E2.1 Ship (tickets T2.01 to T2.02), and sprint S2 with the rows T2.01 Package, T2.02 Release.\n    - The prerequisites are T1.01 none, T1.02 [T1.01], T1.03 none, T1.04 [T1.03], T2.01 [T1.02, T1.04], T2.02 [T2.01].\n    - unknown_prerequisite adds \"T9.99\" to the prerequisites of T2.02.\n    - orphan_ticket adds a row T2.03 Orphan in sprint S2 that no epic lists, with a graph entry with no prerequisite.\n\nModule `hscaffold.model.module.board.record.record` (built by K07):\nclass BoardRecord(BaseModel), with fields roadmap_id: str, kind: BoardItemKind, title: str, tool_id: Optional[str] = None, url: Optional[str] = None, parent: Optional[str] = None, blocked_by: List[str] = [], milestone: Optional[str] = None. It is frozen, with extra keys forbidden and kebab-case aliases.\n\nModule `hscaffold.module.board.board.exception` (built by K08, re-exported from `board_creation_errors.py`): SEBoardCreationError(SEBoardError), SEBoardCreationRoadmapMalformed(SEBoardCreationError) with EXIT_CODE ExitCode.USAGE, and SEBoardCreationRoadmapMissing(SEBoardCreationError) with EXIT_CODE ExitCode.USAGE. Each is built with (cause: str, action: str).\n\nModule `hscaffold.module.board.board.outline.outline` (file `src/hscaffold/module/board/board/outline/outline.py`):\n\nclass BoardOutline:\n  def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None  (Roadmap from hscaffold.module.ticket.opening.roadmap.roadmap; a new Roadmap(root) when None)\n  def records(self) -> List[BoardRecord]\n    Returns, with tool_id and url None:\n    - one phase record per phase number met in the ticket rows: roadmap_id \"P<n>\", kind PHASE, title the row's phase_title without its leading \"P<n>: \", parent None, milestone \"P<n>\";\n    - one epic record per epic: roadmap_id and title split from the row's epic (\"E1.1 Setup\" gives E1.1 and Setup), kind EPIC, parent \"P<n>\", milestone \"P<n>\";\n    - one ticket record per row: roadmap_id the row id, kind TICKET, title the row title, parent its epic id, blocked_by its prerequisites in graph order, milestone \"P<n>\".\n    The order is every phase by number, then every epic by its two numbers, then every ticket by phase then number. For the sample this gives P1, P2, E1.1, E1.2, E2.1, T1.01, T1.02, T1.03, T1.04, T2.01, T2.02 (11 records).\n    Raises:\n    - SEBoardCreationRoadmapMissing when the phases folder holds no *.md page; the cause names Roadmap.PHASES_FOLDER and nothing is read further.\n    - SEBoardCreationRoadmapMalformed when a ticket row has no epic, when a prerequisite is no ticket row, or when Roadmap raises SETicketRoadmapUnreadable (a page or the graph unreadable, or a row missing from the graph). The cause lists each fault with its page or the graph file.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of BoardFile, the tracked board file",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/board/file/test_file.py"
    ],
    "brief": "Write the tests of `BoardFile`, the one class that reads and writes the tracked board file `.hscaffold/board.json`. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) ('Files written', error flow 8a), [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) ('Where it is stored', 'Format and validation'), [BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), and the [platforms budget](docs/specs/05-non-functional/platforms.md): the file is byte-identical on Windows, macOS and Linux. One `TestBoardFile` class, named as sentences:\n- a missing file reads as an empty `BoardRegister`;\n- a write then a read give back an equal register;\n- the bytes written are exactly the pinned JSON text: kebab-case keys, two-space indent, LF line ends only (no `\\r`) and a final newline. Compare `path().read_bytes()` with the expected bytes built in the test;\n- the parent folder `.hscaffold/` is created;\n- a file that is not JSON, or that holds an unknown key, raises `SEBoardCreationFileInvalid`;\n- a write where `.hscaffold` is a plain file raises `SEBoardCreationFileUnwritable`, which works on every system.\n\nBuild registers with `BoardRecord` and `BoardRegister`. Use `tmp_path`, no mocks. The modules do not exist yet.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.board.record.record` (built by K07): class BoardRecord(BaseModel), with fields roadmap_id: str (alias \"roadmap-id\"), kind: BoardItemKind, title: str, tool_id: Optional[str] = None (alias \"tool-id\"), url: Optional[str] = None, parent: Optional[str] = None, blocked_by: List[str] = [] (alias \"blocked-by\"), milestone: Optional[str] = None. It is frozen, with extra keys forbidden and validation by alias or by name.\n\nModule `hscaffold.model.module.board.register.register` (built by K07): class BoardRegister(BaseModel), with fields url: Optional[str] = None and items: List[BoardRecord] = [], and the methods find(roadmap_id: str) -> Optional[BoardRecord], added(record: BoardRecord) -> BoardRegister and located(url: Optional[str]) -> BoardRegister. Every item must have a tool_id, and roadmap ids are unique.\n\nModule `hscaffold.module.board.board.exception` (built by K08, from `board_creation_errors.py`): SEBoardCreationFileInvalid(SEBoardCreationError) with EXIT_CODE ExitCode.FAILURE, and SEBoardCreationFileUnwritable(SEBoardCreationError) with EXIT_CODE ExitCode.FAILURE. Each is built with (cause: str, action: str).\n\nModule `hscaffold.module.board.board.file.file` (file `src/hscaffold/module/board/board/file/file.py`):\n\nclass BoardFile: reads and writes the tracked board file.\n  PATH: ClassVar[str] = \".hscaffold/board.json\"\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  def path(self) -> Path: root / PATH\n  def read(self) -> BoardRegister\n    A missing file gives BoardRegister(). Otherwise the file is read as UTF-8 and validated with BoardRegister.model_validate(json.loads(text)).\n    Raises SEBoardCreationFileInvalid when the file cannot be read, is not JSON, or does not validate. The cause names PATH and the error type, never the content.\n  def write(self, register: BoardRegister) -> None\n    Creates the parent folder, then writes json.dumps(register.model_dump(mode=\"json\", by_alias=True), indent=2, ensure_ascii=False) + \"\\n\" in UTF-8 with LF line ends on every system (newline=\"\\n\").\n    Raises SEBoardCreationFileUnwritable on OSError. The cause names PATH.",
    "done_when": "The file exists. `uv run ruff check tests/module/board/board/file` passes. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/board/board/file -n 2` fails only because `hscaffold.module.board.board.file` (and the models and errors it needs) is not built yet.",
    "interface": "Module `hscaffold.model.module.board.record.record` (built by K07): class BoardRecord(BaseModel), with fields roadmap_id: str (alias \"roadmap-id\"), kind: BoardItemKind, title: str, tool_id: Optional[str] = None (alias \"tool-id\"), url: Optional[str] = None, parent: Optional[str] = None, blocked_by: List[str] = [] (alias \"blocked-by\"), milestone: Optional[str] = None. It is frozen, with extra keys forbidden and validation by alias or by name.\n\nModule `hscaffold.model.module.board.register.register` (built by K07): class BoardRegister(BaseModel), with fields url: Optional[str] = None and items: List[BoardRecord] = [], and the methods find(roadmap_id: str) -> Optional[BoardRecord], added(record: BoardRecord) -> BoardRegister and located(url: Optional[str]) -> BoardRegister. Every item must have a tool_id, and roadmap ids are unique.\n\nModule `hscaffold.module.board.board.exception` (built by K08, from `board_creation_errors.py`): SEBoardCreationFileInvalid(SEBoardCreationError) with EXIT_CODE ExitCode.FAILURE, and SEBoardCreationFileUnwritable(SEBoardCreationError) with EXIT_CODE ExitCode.FAILURE. Each is built with (cause: str, action: str).\n\nModule `hscaffold.module.board.board.file.file` (file `src/hscaffold/module/board/board/file/file.py`):\n\nclass BoardFile: reads and writes the tracked board file.\n  PATH: ClassVar[str] = \".hscaffold/board.json\"\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  def path(self) -> Path: root / PATH\n  def read(self) -> BoardRegister\n    A missing file gives BoardRegister(). Otherwise the file is read as UTF-8 and validated with BoardRegister.model_validate(json.loads(text)).\n    Raises SEBoardCreationFileInvalid when the file cannot be read, is not JSON, or does not validate. The cause names PATH and the error type, never the content.\n  def write(self, register: BoardRegister) -> None\n    Creates the parent folder, then writes json.dumps(register.model_dump(mode=\"json\", by_alias=True), indent=2, ensure_ascii=False) + \"\\n\" in UTF-8 with LF line ends on every system (newline=\"\\n\").\n    Raises SEBoardCreationFileUnwritable on OSError. The cause names PATH.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the SEBoardCreation error family",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/board/exception/test_board_creation_errors.py"
    ],
    "brief": "Write the tests of the board creation's error family. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), error flows 2a, 3b, 3c, 6c and 8a, which the errors stand for; AGENT.md 'Exceptions'. Mirror `tests/module/board/exception/test_board_errors.py`, which you read for its style. One `TestBoardCreationErrors` class:\n- every error is importable from the package `hscaffold.module.board.board.exception`;\n- each subclasses `SEBoardCreationError`, which subclasses `SEBoardError` of `hscaffold.module.board.exception`;\n- each has the pinned `EXIT_CODE` (parametrised);\n- each keeps the cause and the action it was built with;\n- the package's `__all__` is sorted and lists the seven names.\n\nThe module does not exist yet.\n\nInterface (the tests and the code meet on it): Package `hscaffold.module.board.board.exception` (file `src/hscaffold/module/board/board/exception/board_creation_errors.py`, re-exported by `exception/__init__.py` in a sorted __all__ of the seven names).\n\nEach error is built with SEError's own constructor (cause: str, action: str):\n  class SEBoardCreationError(SEBoardError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. The base of every error of `hscaffold board create`. SEBoardError is from hscaffold.module.board.exception, ExitCode from hscaffold.core.exception.enums.\n  class SEBoardCreationFileInvalid(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tracked board file cannot be read or validated.\n  class SEBoardCreationFileUnwritable(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tracked board file cannot be written.\n  class SEBoardCreationRoadmapMalformed(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. A page or the graph is malformed.\n  class SEBoardCreationRoadmapMissing(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. The roadmap has no phase page.\n  class SEBoardCreationToolFailed(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tool failed or refused a call midway.\n  class SEBoardCreationToolRefused(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. The credentials are missing or refused.",
    "done_when": "The file exists. `uv run ruff check tests/module/board/board/exception` passes. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/board/board/exception -n 2` fails only because `hscaffold.module.board.board.exception` is not built yet.",
    "interface": "Package `hscaffold.module.board.board.exception` (file `src/hscaffold/module/board/board/exception/board_creation_errors.py`, re-exported by `exception/__init__.py` in a sorted __all__ of the seven names).\n\nEach error is built with SEError's own constructor (cause: str, action: str):\n  class SEBoardCreationError(SEBoardError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. The base of every error of `hscaffold board create`. SEBoardError is from hscaffold.module.board.exception, ExitCode from hscaffold.core.exception.enums.\n  class SEBoardCreationFileInvalid(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tracked board file cannot be read or validated.\n  class SEBoardCreationFileUnwritable(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tracked board file cannot be written.\n  class SEBoardCreationRoadmapMalformed(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. A page or the graph is malformed.\n  class SEBoardCreationRoadmapMissing(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. The roadmap has no phase page.\n  class SEBoardCreationToolFailed(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tool failed or refused a call midway.\n  class SEBoardCreationToolRefused(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. The credentials are missing or refused.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the BoardCreation flow on stand-in tools",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/board/creation/conftest.py",
      "tests/module/board/board/creation/stand_in_tool.py",
      "tests/module/board/board/creation/test_creation.py",
      "tests/module/board/board/creation/test_option.py",
      "tests/module/board/board/creation/test_failure.py",
      "tests/module/board/board/creation/test_tracking.py"
    ],
    "brief": "Write the acceptance tests of `hscaffold board create` at the module level, against a stand-in project-management tool that makes no network call. Acceptance criteria 1 to 8 of `docs/tickets/T6.01/TICKET.md`. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), [REQ-T04-06](docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md), the [project-management interface](docs/technical/interfaces/pm-tool.md), and the [platforms](docs/specs/05-non-functional/platforms.md), [reliability](docs/specs/05-non-functional/reliability-and-repeatability.md) and [security](docs/specs/05-non-functional/security.md) budgets.\n\nFiles:\n- `stand_in_tool.py` holds one class, `StandInTool(ProjectToolAdapter)`, which implements every abstract operation of `src/hscaffold/extension/adapter/pm/tool.py` (read it) in memory, as pinned below.\n- `conftest.py` holds the fixtures:\n  - a project root with `harness.yaml` (tool `github-projects`, `jira` or `gitlab`), written to the same shape as `tests/command/board/conftest.py`;\n  - the sample roadmap, written by `SampleRoadmap().write(root)` of `tests.module.board.board.sample_roadmap`. That helper is written by K02 in this same wave, so it may not be in your worktree: never create or change `tests/module/board/board/sample_roadmap.py`, import it, and rely only on its signature `write(self, root: Path, unknown_prerequisite: bool = False, orphan_ticket: bool = False) -> Path`. It writes 2 phase pages (P1 Foundations, P2 Delivery), 3 epics (E1.1 Setup with T1.01 and T1.02, E1.2 Config with T1.03 and T1.04, E2.1 Ship with T2.01 and T2.02) and the ticket graph (T1.02 after T1.01, T1.04 after T1.03, T2.01 after T1.02 and T1.04, T2.02 after T2.01); `unknown_prerequisite=True` adds T9.99 to the prerequisites of T2.02. With no call, the root has no phase page;\n  - a stand-in parametrised over the three adapter ids (\"a stand-in tool per adapter\"), for example a subclass made per id that overrides ID and DISPLAY_NAME;\n  - a `TerminalConsole` whose output `capsys` reads.\n  No helpers.py: the folder is at five Python files.\n\nOne Test class per file, tests named as sentences:\n- `test_creation.py` (`TestBoardCreation`):\n  - AC1: 11 items exist, each ticket's parent link points to its epic and each epic's to its phase, and the tracked file holds 11 records with their tool ids;\n  - AC2: a second run makes no `create_item` call and counts 11 already there;\n  - phases are created before epics, and epics before tickets.\n- `test_option.py` (`TestBoardCreationOption`):\n  - AC3: with `project-management.tool: none` and a stand-in injected, the stand-in gets no call at all, no file is written, the output holds \"roadmap stays in files\", and `create()` returns `ExitCode.SUCCESS`;\n  - AC4: `--dry-run` makes no write call, writes no file, prints the counts per kind and returns `ExitCode.SUCCESS`.\n- `test_failure.py` (`TestBoardCreationFailure`):\n  - AC5: the stand-in fails on the 4th `create_item`; `SEBoardCreationToolFailed` is raised, the tracked file holds exactly the first 3 records (P1, P2, E1.1), and a second run with a working stand-in creates only the 8 remaining items;\n  - AC6: no phase page raises `SEBoardCreationRoadmapMissing` and the stand-in gets no write call;\n  - an unknown prerequisite raises `SEBoardCreationRoadmapMalformed` and nothing is created;\n  - refused access raises `SEBoardCreationToolRefused`, whose action names `hscaffold credentials set`, and nothing is created.\n- `test_tracking.py` (`TestBoardCreationTracking`):\n  - AC7: in a Git repository made with `tests.core.git.sample_repository.SampleRepository`, with the roadmap and `harness.yaml` committed, `git status --porcelain --untracked-files=all` after the run lists only `.hscaffold/board.json`, and the stand-in's token text is in neither that file nor the output;\n  - AC8: the bytes of `.hscaffold/board.json` hold no `\\r` and are equal for the three stand-ins when they give the same tool ids.\n\nPrefer real objects. `unittest.mock` is not used. The production modules do not exist yet.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.board.board.creation.creation` (file `src/hscaffold/module/board/board/creation/creation.py`):\n\nclass BoardCreation(BoardFlow): BoardFlow is from hscaffold.module.board.flow; its harness() loads harness.yaml and raises SEBoardConfigRefused or SEBoardModuleOff.\n  NO_TOOL_LINE: ClassVar[str] = \"No project-management tool is set: the roadmap stays in files only.\"\n  DRY_RUN_LINE: ClassVar[str] = \"Dry run: {phases} phases, {epics} epics and {tickets} tickets would be created, and nothing was written.\"\n  CREATED_LINE: ClassVar[str] = \"Created {created} items, {existing} already there, {linked} links made.\"\n  BOARD_LINE: ClassVar[str] = \"Board: {url}\"\n  CREDENTIALS_ACTION: ClassVar[str] = \"Set the credential of {adapter} with hscaffold credentials set.\"\n  def __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None) -> None\n    Attributes: dry_run: bool; adapter: Optional[ProjectToolAdapter] (when None, built in create() with AdapterLookup().project_tool(config) of hscaffold.extension.adapter.lookup.lookup); outline: BoardOutline (new BoardOutline(root) when None); board_file: BoardFile (new BoardFile(root) when None); created: int = 0; existing: int = 0; linked: int = 0.\n  def create(self) -> ExitCode  (sync; ExitCode from hscaffold.core.exception.enums)\n    The steps, in order:\n    1. config = self.harness().\n    2. When config.project_management.tool is ProjectManagementTool.NONE, print NO_TOOL_LINE (LineKind.INFORMATION) and return ExitCode.SUCCESS. No adapter call is made and nothing is read or written.\n    3. Call adapter.check_access(). SEProjectToolUnauthorizedError raises SEBoardCreationToolRefused, whose action is CREDENTIALS_ACTION with the adapter's ID. Any other SEProjectToolError raises SEBoardCreationToolFailed. No secret is printed.\n    4. records = outline.records(), which may raise SEBoardCreationRoadmapMissing or SEBoardCreationRoadmapMalformed. Then register = board_file.read(). The missing records are those that register.find() does not hold, and existing = the count of the others.\n    5. With dry_run, print DRY_RUN_LINE with the counts per kind of the missing records and return ExitCode.SUCCESS. There is no write call (no ensure_project, ensure_milestone, create_item, link, move_item, update_item, close_item, ensure_labels, assign or remove_label) and no file is written.\n    6. Call adapter.ensure_project(). A Degradation is printed as LineKind.WARNING and the run goes on.\n    7. For each missing record, in outline order:\n       - for a phase, when PmCapability.MILESTONES is in adapter.CAPABILITIES, call adapter.ensure_milestone(roadmap_id) first;\n       - call adapter.create_item(kind, roadmap_id, f\"{roadmap_id} {title}\", body, [], milestone), where milestone is the record's milestone when the tool has MILESTONES and None otherwise, and body is a plain text built from the record that holds no credential;\n       - link a record with a parent through adapter.link(LinkKind.PARENT, child tool_id, parent tool_id);\n       - link a ticket through adapter.link(LinkKind.BLOCKED_BY, ticket tool_id, prerequisite tool_id) for each prerequisite already in the register. Each ItemLink adds 1 to linked, and a Degradation is printed as LineKind.WARNING;\n       - add the record, with the item's tool_id and url, to the register with added(), write it at once with board_file.write(), and add 1 to created.\n       A Degradation returned by create_item, or any SEProjectToolError, stops the loop: the register already written keeps the items created so far, and SEBoardCreationToolFailed is raised from the error, its cause naming the failing operation.\n    8. Write register.located(adapter.board_url()), print CREATED_LINE (LineKind.DONE) and BOARD_LINE when the url is not None, then return ExitCode.SUCCESS.\n    Raises: SEBoardConfigRefused, SEBoardModuleOff, SEBoardCreationToolRefused, SEBoardCreationToolFailed, SEBoardCreationRoadmapMissing, SEBoardCreationRoadmapMalformed, SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable.\n\nModules this flow uses:\n- hscaffold.module.board.board.outline.outline.BoardOutline(root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None), with records() -> List[BoardRecord]. For SampleRoadmap the order is P1, P2, E1.1, E1.2, E2.1, T1.01, T1.02, T1.03, T1.04, T2.01, T2.02.\n- hscaffold.module.board.board.file.file.BoardFile(root: Path, logger: Optional[Logger] = None), with PATH = \".hscaffold/board.json\", path() -> Path, read() -> BoardRegister and write(register: BoardRegister) -> None.\n- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone.\n- hscaffold.model.module.board.register.register.BoardRegister: url and items, with find(roadmap_id) -> Optional[BoardRecord], added(record) -> BoardRegister and located(url) -> BoardRegister.\n- hscaffold.module.board.board.exception: SEBoardCreationError, SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable, SEBoardCreationRoadmapMalformed, SEBoardCreationRoadmapMissing, SEBoardCreationToolFailed and SEBoardCreationToolRefused, each built with (cause, action).\n- hscaffold.extension.adapter.pm.tool.ProjectToolAdapter(project: Optional[ProjectManagementConfig] = None, mapping: Optional[ColumnMapping] = None, logger: Optional[Logger] = None), with its abstract operations; BoardItem, ItemLink, ProjectBoard, AccessCheck and Degradation from hscaffold.model.extension.adapter.pm.*; BoardItemKind, LinkKind and PmCapability from hscaffold.model.extension.adapter.pm.enums; SEProjectToolError and its subclasses from hscaffold.model.extension.adapter.pm.exception.\n\nTest helper `tests/module/board/board/creation/stand_in_tool.py`:\nclass StandInTool(ProjectToolAdapter): ID \"stand-in\", DISPLAY_NAME \"Stand-in\", CAPABILITIES with every PmCapability.\n  __init__(self, fail_on_create: Optional[int] = None, refuse_access: bool = False, token: str = \"stand-in-secret-token\")\n  Attributes:\n  - items: Dict[str, BoardItem], by roadmap id; tool ids are \"#1\", \"#2\" and so on, in creation order;\n  - writes: List[str], the names of the write operations called;\n  - links: List[Tuple[LinkKind, str, str]].\n  Behaviour: create_item returns the existing item when the roadmap id is known. The n-th create_item raises SEProjectToolRefusedError when n == fail_on_create. check_access raises SEProjectToolUnauthorizedError when refuse_access is set. board_url returns \"https://stand-in.example/board\".",
    "done_when": "The six files exist. `uv run ruff check tests/module/board/board/creation` passes. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/board/board/creation -n 2` fails only because `hscaffold.module.board.board.creation` (and the modules it needs), or `tests.module.board.board.sample_roadmap` written by K02 in the same wave, is not built yet.",
    "interface": "Module `hscaffold.module.board.board.creation.creation` (file `src/hscaffold/module/board/board/creation/creation.py`):\n\nclass BoardCreation(BoardFlow): BoardFlow is from hscaffold.module.board.flow; its harness() loads harness.yaml and raises SEBoardConfigRefused or SEBoardModuleOff.\n  NO_TOOL_LINE: ClassVar[str] = \"No project-management tool is set: the roadmap stays in files only.\"\n  DRY_RUN_LINE: ClassVar[str] = \"Dry run: {phases} phases, {epics} epics and {tickets} tickets would be created, and nothing was written.\"\n  CREATED_LINE: ClassVar[str] = \"Created {created} items, {existing} already there, {linked} links made.\"\n  BOARD_LINE: ClassVar[str] = \"Board: {url}\"\n  CREDENTIALS_ACTION: ClassVar[str] = \"Set the credential of {adapter} with hscaffold credentials set.\"\n  def __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None) -> None\n    Attributes: dry_run: bool; adapter: Optional[ProjectToolAdapter] (when None, built in create() with AdapterLookup().project_tool(config) of hscaffold.extension.adapter.lookup.lookup); outline: BoardOutline (new BoardOutline(root) when None); board_file: BoardFile (new BoardFile(root) when None); created: int = 0; existing: int = 0; linked: int = 0.\n  def create(self) -> ExitCode  (sync; ExitCode from hscaffold.core.exception.enums)\n    The steps, in order:\n    1. config = self.harness().\n    2. When config.project_management.tool is ProjectManagementTool.NONE, print NO_TOOL_LINE (LineKind.INFORMATION) and return ExitCode.SUCCESS. No adapter call is made and nothing is read or written.\n    3. Call adapter.check_access(). SEProjectToolUnauthorizedError raises SEBoardCreationToolRefused, whose action is CREDENTIALS_ACTION with the adapter's ID. Any other SEProjectToolError raises SEBoardCreationToolFailed. No secret is printed.\n    4. records = outline.records(), which may raise SEBoardCreationRoadmapMissing or SEBoardCreationRoadmapMalformed. Then register = board_file.read(). The missing records are those that register.find() does not hold, and existing = the count of the others.\n    5. With dry_run, print DRY_RUN_LINE with the counts per kind of the missing records and return ExitCode.SUCCESS. There is no write call (no ensure_project, ensure_milestone, create_item, link, move_item, update_item, close_item, ensure_labels, assign or remove_label) and no file is written.\n    6. Call adapter.ensure_project(). A Degradation is printed as LineKind.WARNING and the run goes on.\n    7. For each missing record, in outline order:\n       - for a phase, when PmCapability.MILESTONES is in adapter.CAPABILITIES, call adapter.ensure_milestone(roadmap_id) first;\n       - call adapter.create_item(kind, roadmap_id, f\"{roadmap_id} {title}\", body, [], milestone), where milestone is the record's milestone when the tool has MILESTONES and None otherwise, and body is a plain text built from the record that holds no credential;\n       - link a record with a parent through adapter.link(LinkKind.PARENT, child tool_id, parent tool_id);\n       - link a ticket through adapter.link(LinkKind.BLOCKED_BY, ticket tool_id, prerequisite tool_id) for each prerequisite already in the register. Each ItemLink adds 1 to linked, and a Degradation is printed as LineKind.WARNING;\n       - add the record, with the item's tool_id and url, to the register with added(), write it at once with board_file.write(), and add 1 to created.\n       A Degradation returned by create_item, or any SEProjectToolError, stops the loop: the register already written keeps the items created so far, and SEBoardCreationToolFailed is raised from the error, its cause naming the failing operation.\n    8. Write register.located(adapter.board_url()), print CREATED_LINE (LineKind.DONE) and BOARD_LINE when the url is not None, then return ExitCode.SUCCESS.\n    Raises: SEBoardConfigRefused, SEBoardModuleOff, SEBoardCreationToolRefused, SEBoardCreationToolFailed, SEBoardCreationRoadmapMissing, SEBoardCreationRoadmapMalformed, SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable.\n\nModules this flow uses:\n- hscaffold.module.board.board.outline.outline.BoardOutline(root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None), with records() -> List[BoardRecord]. For SampleRoadmap the order is P1, P2, E1.1, E1.2, E2.1, T1.01, T1.02, T1.03, T1.04, T2.01, T2.02.\n- hscaffold.module.board.board.file.file.BoardFile(root: Path, logger: Optional[Logger] = None), with PATH = \".hscaffold/board.json\", path() -> Path, read() -> BoardRegister and write(register: BoardRegister) -> None.\n- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone.\n- hscaffold.model.module.board.register.register.BoardRegister: url and items, with find(roadmap_id) -> Optional[BoardRecord], added(record) -> BoardRegister and located(url) -> BoardRegister.\n- hscaffold.module.board.board.exception: SEBoardCreationError, SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable, SEBoardCreationRoadmapMalformed, SEBoardCreationRoadmapMissing, SEBoardCreationToolFailed and SEBoardCreationToolRefused, each built with (cause, action).\n- hscaffold.extension.adapter.pm.tool.ProjectToolAdapter(project: Optional[ProjectManagementConfig] = None, mapping: Optional[ColumnMapping] = None, logger: Optional[Logger] = None), with its abstract operations; BoardItem, ItemLink, ProjectBoard, AccessCheck and Degradation from hscaffold.model.extension.adapter.pm.*; BoardItemKind, LinkKind and PmCapability from hscaffold.model.extension.adapter.pm.enums; SEProjectToolError and its subclasses from hscaffold.model.extension.adapter.pm.exception.\n\nTest helper `tests/module/board/board/creation/stand_in_tool.py`:\nclass StandInTool(ProjectToolAdapter): ID \"stand-in\", DISPLAY_NAME \"Stand-in\", CAPABILITIES with every PmCapability.\n  __init__(self, fail_on_create: Optional[int] = None, refuse_access: bool = False, token: str = \"stand-in-secret-token\")\n  Attributes:\n  - items: Dict[str, BoardItem], by roadmap id; tool ids are \"#1\", \"#2\" and so on, in creation order;\n  - writes: List[str], the names of the write operations called;\n  - links: List[Tuple[LinkKind, str, str]].\n  Behaviour: create_item returns the existing item when the roadmap id is known. The n-th create_item raises SEProjectToolRefusedError when n == fail_on_create. check_access raises SEProjectToolUnauthorizedError when refuse_access is set. board_url returns \"https://stand-in.example/board\".",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the hscaffold board create command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/board/test_create.py"
    ],
    "brief": "Write the command-level tests of `hscaffold board create [--dry-run]`. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) ('Commands and configuration', alternative flows 5a and 6a) and [REQ-T04-06](docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md); AGENT.md's top section on commands (Typer only in `command/`, no logic in a command class). Use the fixtures of `tests/command/board/conftest.py` as they are, never changing that file. `repository` is a Git sample with `harness.yaml` whose `project-management.tool` is `none`, and `invoke` runs the Typer application with `CliRunner`. Look at `tests/command/board/test_release.py` for the style. One `TestCreateCommand` class, named as sentences:\n- `hscaffold board --help` lists `create`;\n- `hscaffold board create --help` shows `--dry-run`;\n- with tool `none`, `board create` exits 0, prints a line holding \"roadmap stays in files\", and writes no `.hscaffold/board.json`;\n- with tool `none`, `board create --dry-run` exits 0;\n- without `harness.yaml`, `board create` exits non-zero.\n\nThe command does not exist yet.\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.board.create` (file `src/hscaffold/command/board/create.py`):\n\nclass CreateCommand(LifecycleCommand): LifecycleCommand is from hscaffold.command.lifecycle.lifecycle. The command class of `hscaffold board create`, which holds no logic.\n  NAME: ClassVar[str] = \"create\"\n  HELP: ClassVar[str] = \"Create the board of the roadmap on the project-management tool, each item once.\"\n  DRY_RUN_HELP: ClassVar[str] = \"Print how many items would be created, and write nothing.\"\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def callback(self) -> Callable[..., None]: returns the bound create method.\n  def register(self, app: typer.Typer) -> None: app.command(name=NAME, help=HELP)(self.create).\n  def create(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None\n    Body: code = BoardCreation(self._roots().project, dry_run).create(), then self._leave(ctx, code).\n\nModule `hscaffold.command.board.board`: class BoardCommand gains the attribute create: CreateCommand, built in __init__ with CreateCommand(), and register() calls self.create.register(group) beside self.branches.register(group). Everything else is unchanged.\n\nUsed module: `hscaffold.module.board.board.creation.creation.BoardCreation(root: Path, dry_run: bool = False, console=None, adapter=None, outline=None, board_file=None, logger=None)`, whose create() -> ExitCode returns ExitCode.SUCCESS and prints \"No project-management tool is set: the roadmap stays in files only.\" when project-management.tool is none. Its SEBoardError errors carry an EXIT_CODE that LifecycleCommand turns into the exit code.",
    "done_when": "The file exists. `uv run ruff check tests/command/board/test_create.py` passes. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/command/board/test_create.py -n 2` fails only because `board create` is not registered yet.",
    "interface": "Module `hscaffold.command.board.create` (file `src/hscaffold/command/board/create.py`):\n\nclass CreateCommand(LifecycleCommand): LifecycleCommand is from hscaffold.command.lifecycle.lifecycle. The command class of `hscaffold board create`, which holds no logic.\n  NAME: ClassVar[str] = \"create\"\n  HELP: ClassVar[str] = \"Create the board of the roadmap on the project-management tool, each item once.\"\n  DRY_RUN_HELP: ClassVar[str] = \"Print how many items would be created, and write nothing.\"\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def callback(self) -> Callable[..., None]: returns the bound create method.\n  def register(self, app: typer.Typer) -> None: app.command(name=NAME, help=HELP)(self.create).\n  def create(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None\n    Body: code = BoardCreation(self._roots().project, dry_run).create(), then self._leave(ctx, code).\n\nModule `hscaffold.command.board.board`: class BoardCommand gains the attribute create: CreateCommand, built in __init__ with CreateCommand(), and register() calls self.create.register(group) beside self.branches.register(group). Everything else is unchanged.\n\nUsed module: `hscaffold.module.board.board.creation.creation.BoardCreation(root: Path, dry_run: bool = False, console=None, adapter=None, outline=None, board_file=None, logger=None)`, whose create() -> ExitCode returns ExitCode.SUCCESS and prints \"No project-management tool is set: the roadmap stays in files only.\" when project-management.tool is none. Its SEBoardError errors carry an EXIT_CODE that LifecycleCommand turns into the exit code.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "BoardRecord and BoardRegister models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/board/record/__init__.py",
      "src/hscaffold/model/module/board/record/record.py",
      "src/hscaffold/model/module/board/record/exception/__init__.py",
      "src/hscaffold/model/module/board/record/exception/board_record_exceptions.py",
      "src/hscaffold/model/module/board/register/__init__.py",
      "src/hscaffold/model/module/board/register/register.py",
      "src/hscaffold/model/module/board/register/exception/__init__.py",
      "src/hscaffold/model/module/board/register/exception/board_register_exceptions.py"
    ],
    "brief": "Build the two Pydantic models of the tracked board file and their grouped exceptions, so that K01's tests pass. Specifications: [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) and [BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md): the tracked record holds nothing that changes at a move. Follow AGENT.md 'Models (D37)', 'Pydantic models', 'Exceptions' and 'Data names (D38)':\n- every field has `Field(description=...)` and a `validate_<field>` `mode=\"before\"` validator, without `@classmethod`, that raises its own exception;\n- `None` becomes the default;\n- strings are stripped and empty ones refused;\n- the models never log and import only `hscaffold.model` and `hscaffold.core.exception`;\n- the exception files start with their `SEInvalid<Model>Exception` base, then the others sorted by name, and are re-exported by `exception/__init__.py` in a sorted `__all__`.\n\nModel the kebab-case alias configuration on `src/hscaffold/model/module/board/release/record/record.py`. The `__init__.py` files of `record/` and `register/` stay empty but for `from __future__ import annotations`. Tests: `tests/model/module/board/record/test_record.py` and `tests/model/module/board/register/test_register.py` (K01).\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.board.record.record` (file `src/hscaffold/model/module/board/record/record.py`):\n\nclass BoardRecord(BaseModel): the tracked record of one board item (E-F6-01).\n  model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True)\n  ROADMAP_ID_PATTERN: ClassVar[str] = r\"^(P\\d+|E\\d+\\.\\d+|T\\d+\\.\\d{2})$\"\n  roadmap_id: str  (alias \"roadmap-id\", required; stripped, must match ROADMAP_ID_PATTERN, else SEBoardRecordInvalidRoadmapId)\n  kind: BoardItemKind  (required; a BoardItemKind or its value, else SEBoardRecordInvalidKind; BoardItemKind from hscaffold.model.extension.adapter.pm.enums)\n  title: str  (required; stripped, non-empty string, else SEBoardRecordInvalidTitle)\n  tool_id: Optional[str] = None  (alias \"tool-id\"; None or a stripped non-empty string, else SEBoardRecordInvalidToolId)\n  url: Optional[str] = None  (None or a stripped non-empty string, else SEBoardRecordInvalidUrl)\n  parent: Optional[str] = None  (None or a roadmap id matching ROADMAP_ID_PATTERN, else SEBoardRecordInvalidParent)\n  blocked_by: List[str] = []  (alias \"blocked-by\"; None becomes []; a list of ticket ids matching r\"^T\\d+\\.\\d{2}$\", else SEBoardRecordInvalidBlockedBy)\n  milestone: Optional[str] = None  (None or a stripped non-empty string, else SEBoardRecordInvalidMilestone)\n  @model_validator(mode=\"after\") validate_consistency(self) -> BoardRecord:\n    - the kind matches the id prefix (P phase, E epic, T ticket), else SEBoardRecordKindMismatch\n    - a phase has no parent, an epic's parent is a P id, a ticket's parent is an E id, else SEBoardRecordParentMismatch\n    - blocked_by is non-empty only on a ticket, else SEBoardRecordBlockedByMismatch\n\nPackage `hscaffold.model.module.board.record.exception` (file `exception/board_record_exceptions.py`, re-exported by `exception/__init__.py` in a sorted __all__), each built with (cause: str, action: str):\n  SEInvalidBoardRecordException(SEInvalidModelException)  (SEInvalidModelException from hscaffold.core.exception)\n  SEBoardRecordBlockedByMismatch, SEBoardRecordInvalidBlockedBy, SEBoardRecordInvalidKind, SEBoardRecordInvalidMilestone, SEBoardRecordInvalidParent, SEBoardRecordInvalidRoadmapId, SEBoardRecordInvalidTitle, SEBoardRecordInvalidToolId, SEBoardRecordInvalidUrl, SEBoardRecordKindMismatch, SEBoardRecordParentMismatch: each subclasses SEInvalidBoardRecordException\n\nModule `hscaffold.model.module.board.register.register` (file `src/hscaffold/model/module/board/register/register.py`):\n\nclass BoardRegister(BaseModel): the content of the tracked board file `.hscaffold/board.json`.\n  model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True)\n  url: Optional[str] = None  (the board's address; None or a stripped non-empty string, else SEBoardRegisterInvalidUrl)\n  items: List[BoardRecord] = []  (None becomes []; a list of BoardRecord or their mappings, else SEBoardRegisterInvalidItems; a bad item raises its own SEBoardRecord* exception)\n  @model_validator(mode=\"after\") validate_items(self) -> BoardRegister:\n    - two items with the same roadmap_id raise SEBoardRegisterDuplicateItem\n    - an item whose tool_id is None raises SEBoardRegisterItemWithoutToolId\n  def find(self, roadmap_id: str) -> Optional[BoardRecord]: the item with that roadmap id, or None\n  def added(self, record: BoardRecord) -> BoardRegister: a new validated register with the record appended at the end; the same rules apply (SEBoardRegisterDuplicateItem, SEBoardRegisterItemWithoutToolId)\n  def located(self, url: Optional[str]) -> BoardRegister: a new validated register whose url is replaced\n\nPackage `hscaffold.model.module.board.register.exception` (file `exception/board_register_exceptions.py`, re-exported by `exception/__init__.py` in a sorted __all__), each built with (cause: str, action: str):\n  SEInvalidBoardRegisterException(SEInvalidModelException)\n  SEBoardRegisterDuplicateItem, SEBoardRegisterInvalidItems, SEBoardRegisterInvalidUrl, SEBoardRegisterItemWithoutToolId: each subclasses SEInvalidBoardRegisterException\n\nSerialised form: model_dump(mode=\"json\", by_alias=True) gives the keys roadmap-id, kind, title, tool-id, url, parent, blocked-by, milestone for a record, and url, items for a register.",
    "done_when": "`uv run pytest tests/model/module/board/record tests/model/module/board/register -n 2` passes. So do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/board` and `uv run mypy src/hscaffold/model/module/board`.",
    "interface": "Module `hscaffold.model.module.board.record.record` (file `src/hscaffold/model/module/board/record/record.py`):\n\nclass BoardRecord(BaseModel): the tracked record of one board item (E-F6-01).\n  model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True)\n  ROADMAP_ID_PATTERN: ClassVar[str] = r\"^(P\\d+|E\\d+\\.\\d+|T\\d+\\.\\d{2})$\"\n  roadmap_id: str  (alias \"roadmap-id\", required; stripped, must match ROADMAP_ID_PATTERN, else SEBoardRecordInvalidRoadmapId)\n  kind: BoardItemKind  (required; a BoardItemKind or its value, else SEBoardRecordInvalidKind; BoardItemKind from hscaffold.model.extension.adapter.pm.enums)\n  title: str  (required; stripped, non-empty string, else SEBoardRecordInvalidTitle)\n  tool_id: Optional[str] = None  (alias \"tool-id\"; None or a stripped non-empty string, else SEBoardRecordInvalidToolId)\n  url: Optional[str] = None  (None or a stripped non-empty string, else SEBoardRecordInvalidUrl)\n  parent: Optional[str] = None  (None or a roadmap id matching ROADMAP_ID_PATTERN, else SEBoardRecordInvalidParent)\n  blocked_by: List[str] = []  (alias \"blocked-by\"; None becomes []; a list of ticket ids matching r\"^T\\d+\\.\\d{2}$\", else SEBoardRecordInvalidBlockedBy)\n  milestone: Optional[str] = None  (None or a stripped non-empty string, else SEBoardRecordInvalidMilestone)\n  @model_validator(mode=\"after\") validate_consistency(self) -> BoardRecord:\n    - the kind matches the id prefix (P phase, E epic, T ticket), else SEBoardRecordKindMismatch\n    - a phase has no parent, an epic's parent is a P id, a ticket's parent is an E id, else SEBoardRecordParentMismatch\n    - blocked_by is non-empty only on a ticket, else SEBoardRecordBlockedByMismatch\n\nPackage `hscaffold.model.module.board.record.exception` (file `exception/board_record_exceptions.py`, re-exported by `exception/__init__.py` in a sorted __all__), each built with (cause: str, action: str):\n  SEInvalidBoardRecordException(SEInvalidModelException)  (SEInvalidModelException from hscaffold.core.exception)\n  SEBoardRecordBlockedByMismatch, SEBoardRecordInvalidBlockedBy, SEBoardRecordInvalidKind, SEBoardRecordInvalidMilestone, SEBoardRecordInvalidParent, SEBoardRecordInvalidRoadmapId, SEBoardRecordInvalidTitle, SEBoardRecordInvalidToolId, SEBoardRecordInvalidUrl, SEBoardRecordKindMismatch, SEBoardRecordParentMismatch: each subclasses SEInvalidBoardRecordException\n\nModule `hscaffold.model.module.board.register.register` (file `src/hscaffold/model/module/board/register/register.py`):\n\nclass BoardRegister(BaseModel): the content of the tracked board file `.hscaffold/board.json`.\n  model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True)\n  url: Optional[str] = None  (the board's address; None or a stripped non-empty string, else SEBoardRegisterInvalidUrl)\n  items: List[BoardRecord] = []  (None becomes []; a list of BoardRecord or their mappings, else SEBoardRegisterInvalidItems; a bad item raises its own SEBoardRecord* exception)\n  @model_validator(mode=\"after\") validate_items(self) -> BoardRegister:\n    - two items with the same roadmap_id raise SEBoardRegisterDuplicateItem\n    - an item whose tool_id is None raises SEBoardRegisterItemWithoutToolId\n  def find(self, roadmap_id: str) -> Optional[BoardRecord]: the item with that roadmap id, or None\n  def added(self, record: BoardRecord) -> BoardRegister: a new validated register with the record appended at the end; the same rules apply (SEBoardRegisterDuplicateItem, SEBoardRegisterItemWithoutToolId)\n  def located(self, url: Optional[str]) -> BoardRegister: a new validated register whose url is replaced\n\nPackage `hscaffold.model.module.board.register.exception` (file `exception/board_register_exceptions.py`, re-exported by `exception/__init__.py` in a sorted __all__), each built with (cause: str, action: str):\n  SEInvalidBoardRegisterException(SEInvalidModelException)\n  SEBoardRegisterDuplicateItem, SEBoardRegisterInvalidItems, SEBoardRegisterInvalidUrl, SEBoardRegisterItemWithoutToolId: each subclasses SEInvalidBoardRegisterException\n\nSerialised form: model_dump(mode=\"json\", by_alias=True) gives the keys roadmap-id, kind, title, tool-id, url, parent, blocked-by, milestone for a record, and url, items for a register.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "SEBoardCreation error family",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/module/board/board/__init__.py",
      "src/hscaffold/module/board/board/exception/__init__.py",
      "src/hscaffold/module/board/board/exception/board_creation_errors.py"
    ],
    "brief": "Create the package `src/hscaffold/module/board/board/` (an `__init__.py` holding only `from __future__ import annotations`). Add its error family, so that K04's tests pass. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), error flows 2a, 3b, 3c, 6c and 8a. Follow AGENT.md 'Exceptions' and the existing `src/hscaffold/module/board/exception/board_errors.py`, which you read for the shape:\n- one family per file, base first, then the others sorted by name;\n- each class has a docstring `Raised when ...` with `EXIT_CODE` under `Attributes:`;\n- the package `__init__.py` re-exports the seven names in a sorted `__all__`.\n\nTests: `tests/module/board/board/exception/test_board_creation_errors.py` (K04).\n\nInterface (the tests and the code meet on it): Package `hscaffold.module.board.board.exception` (file `src/hscaffold/module/board/board/exception/board_creation_errors.py`, re-exported by `exception/__init__.py` in a sorted __all__ of the seven names).\n\nEach error is built with SEError's own constructor (cause: str, action: str):\n  class SEBoardCreationError(SEBoardError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. The base of every error of `hscaffold board create`. SEBoardError is from hscaffold.module.board.exception, ExitCode from hscaffold.core.exception.enums.\n  class SEBoardCreationFileInvalid(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tracked board file cannot be read or validated.\n  class SEBoardCreationFileUnwritable(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tracked board file cannot be written.\n  class SEBoardCreationRoadmapMalformed(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. A page or the graph is malformed.\n  class SEBoardCreationRoadmapMissing(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. The roadmap has no phase page.\n  class SEBoardCreationToolFailed(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tool failed or refused a call midway.\n  class SEBoardCreationToolRefused(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. The credentials are missing or refused.",
    "done_when": "`uv run pytest tests/module/board/board/exception -n 2` passes. So do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/board` and `uv run mypy src/hscaffold/module/board/board`.",
    "interface": "Package `hscaffold.module.board.board.exception` (file `src/hscaffold/module/board/board/exception/board_creation_errors.py`, re-exported by `exception/__init__.py` in a sorted __all__ of the seven names).\n\nEach error is built with SEError's own constructor (cause: str, action: str):\n  class SEBoardCreationError(SEBoardError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. The base of every error of `hscaffold board create`. SEBoardError is from hscaffold.module.board.exception, ExitCode from hscaffold.core.exception.enums.\n  class SEBoardCreationFileInvalid(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tracked board file cannot be read or validated.\n  class SEBoardCreationFileUnwritable(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tracked board file cannot be written.\n  class SEBoardCreationRoadmapMalformed(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. A page or the graph is malformed.\n  class SEBoardCreationRoadmapMissing(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. The roadmap has no phase page.\n  class SEBoardCreationToolFailed(SEBoardCreationError): EXIT_CODE = ExitCode.FAILURE. The tool failed or refused a call midway.\n  class SEBoardCreationToolRefused(SEBoardCreationError): EXIT_CODE = ExitCode.USAGE. The credentials are missing or refused.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "BoardOutline: the roadmap's phases, epics and tickets as records",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/board/board/outline/__init__.py",
      "src/hscaffold/module/board/board/outline/outline.py"
    ],
    "brief": "Build `BoardOutline`, which reads the roadmap through the existing `Roadmap` reader. Use `src/hscaffold/module/ticket/opening/roadmap/roadmap.py` and its `rows()`, never a parser of your own. It returns the ordered board records of every phase, epic and ticket, so that K02's tests pass. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) (step 3, error flows 3b and 3c), [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) and [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md). Layout: [repository layout](docs/specs/03-technical/repository-layout.md). A module may import another module's class, as `module/spec/` does with `module/ticket/`. Follow AGENT.md:\n- class layout with the two banners;\n- a Google docstring on every method;\n- the logger stored by the class itself;\n- `DEBUG` for steps and `INFO` for the count read;\n- an `ERROR` log just before each `raise`, keeping the cause with `from error`;\n- patterns as `ClassVar`s, nothing at module level, no `|` unions.\n\nTests: `tests/module/board/board/outline/test_outline.py`, with the helper `tests/module/board/board/sample_roadmap.py` (K02).\n\nInterface (the tests and the code meet on it): Test helper `tests/module/board/board/sample_roadmap.py`:\n\nclass SampleRoadmap:\n  def write(self, root: Path, unknown_prerequisite: bool = False, orphan_ticket: bool = False) -> Path\n    Writes, under root / \"docs/specs/00-vision/roadmap/phases\", two phase pages and gantt/ticket-graph.json, and returns that phases folder.\n    - 01-p1-foundations.md has the H1 \"# 🛣️ P1: Foundations\", epics E1.1 Setup (tickets T1.01 to T1.02) and E1.2 Config (tickets T1.03, T1.04), and sprint S1 with the rows T1.01 Repository, T1.02 Settings, T1.03 Loader, T1.04 Checks.\n    - 02-p2-delivery.md has the H1 \"# 🛣️ P2: Delivery\", epic E2.1 Ship (tickets T2.01 to T2.02), and sprint S2 with the rows T2.01 Package, T2.02 Release.\n    - The prerequisites are T1.01 none, T1.02 [T1.01], T1.03 none, T1.04 [T1.03], T2.01 [T1.02, T1.04], T2.02 [T2.01].\n    - unknown_prerequisite adds \"T9.99\" to the prerequisites of T2.02.\n    - orphan_ticket adds a row T2.03 Orphan in sprint S2 that no epic lists, with a graph entry with no prerequisite.\n\nModule `hscaffold.model.module.board.record.record` (built by K07):\nclass BoardRecord(BaseModel), with fields roadmap_id: str, kind: BoardItemKind, title: str, tool_id: Optional[str] = None, url: Optional[str] = None, parent: Optional[str] = None, blocked_by: List[str] = [], milestone: Optional[str] = None. It is frozen, with extra keys forbidden and kebab-case aliases.\n\nModule `hscaffold.module.board.board.exception` (built by K08, re-exported from `board_creation_errors.py`): SEBoardCreationError(SEBoardError), SEBoardCreationRoadmapMalformed(SEBoardCreationError) with EXIT_CODE ExitCode.USAGE, and SEBoardCreationRoadmapMissing(SEBoardCreationError) with EXIT_CODE ExitCode.USAGE. Each is built with (cause: str, action: str).\n\nModule `hscaffold.module.board.board.outline.outline` (file `src/hscaffold/module/board/board/outline/outline.py`):\n\nclass BoardOutline:\n  def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None  (Roadmap from hscaffold.module.ticket.opening.roadmap.roadmap; a new Roadmap(root) when None)\n  def records(self) -> List[BoardRecord]\n    Returns, with tool_id and url None:\n    - one phase record per phase number met in the ticket rows: roadmap_id \"P<n>\", kind PHASE, title the row's phase_title without its leading \"P<n>: \", parent None, milestone \"P<n>\";\n    - one epic record per epic: roadmap_id and title split from the row's epic (\"E1.1 Setup\" gives E1.1 and Setup), kind EPIC, parent \"P<n>\", milestone \"P<n>\";\n    - one ticket record per row: roadmap_id the row id, kind TICKET, title the row title, parent its epic id, blocked_by its prerequisites in graph order, milestone \"P<n>\".\n    The order is every phase by number, then every epic by its two numbers, then every ticket by phase then number. For the sample this gives P1, P2, E1.1, E1.2, E2.1, T1.01, T1.02, T1.03, T1.04, T2.01, T2.02 (11 records).\n    Raises:\n    - SEBoardCreationRoadmapMissing when the phases folder holds no *.md page; the cause names Roadmap.PHASES_FOLDER and nothing is read further.\n    - SEBoardCreationRoadmapMalformed when a ticket row has no epic, when a prerequisite is no ticket row, or when Roadmap raises SETicketRoadmapUnreadable (a page or the graph unreadable, or a row missing from the graph). The cause lists each fault with its page or the graph file.",
    "done_when": "`uv run pytest tests/module/board/board/outline -n 2` passes. So do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/board` and `uv run mypy src/hscaffold/module/board/board`.",
    "interface": "Test helper `tests/module/board/board/sample_roadmap.py`:\n\nclass SampleRoadmap:\n  def write(self, root: Path, unknown_prerequisite: bool = False, orphan_ticket: bool = False) -> Path\n    Writes, under root / \"docs/specs/00-vision/roadmap/phases\", two phase pages and gantt/ticket-graph.json, and returns that phases folder.\n    - 01-p1-foundations.md has the H1 \"# 🛣️ P1: Foundations\", epics E1.1 Setup (tickets T1.01 to T1.02) and E1.2 Config (tickets T1.03, T1.04), and sprint S1 with the rows T1.01 Repository, T1.02 Settings, T1.03 Loader, T1.04 Checks.\n    - 02-p2-delivery.md has the H1 \"# 🛣️ P2: Delivery\", epic E2.1 Ship (tickets T2.01 to T2.02), and sprint S2 with the rows T2.01 Package, T2.02 Release.\n    - The prerequisites are T1.01 none, T1.02 [T1.01], T1.03 none, T1.04 [T1.03], T2.01 [T1.02, T1.04], T2.02 [T2.01].\n    - unknown_prerequisite adds \"T9.99\" to the prerequisites of T2.02.\n    - orphan_ticket adds a row T2.03 Orphan in sprint S2 that no epic lists, with a graph entry with no prerequisite.\n\nModule `hscaffold.model.module.board.record.record` (built by K07):\nclass BoardRecord(BaseModel), with fields roadmap_id: str, kind: BoardItemKind, title: str, tool_id: Optional[str] = None, url: Optional[str] = None, parent: Optional[str] = None, blocked_by: List[str] = [], milestone: Optional[str] = None. It is frozen, with extra keys forbidden and kebab-case aliases.\n\nModule `hscaffold.module.board.board.exception` (built by K08, re-exported from `board_creation_errors.py`): SEBoardCreationError(SEBoardError), SEBoardCreationRoadmapMalformed(SEBoardCreationError) with EXIT_CODE ExitCode.USAGE, and SEBoardCreationRoadmapMissing(SEBoardCreationError) with EXIT_CODE ExitCode.USAGE. Each is built with (cause: str, action: str).\n\nModule `hscaffold.module.board.board.outline.outline` (file `src/hscaffold/module/board/board/outline/outline.py`):\n\nclass BoardOutline:\n  def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None  (Roadmap from hscaffold.module.ticket.opening.roadmap.roadmap; a new Roadmap(root) when None)\n  def records(self) -> List[BoardRecord]\n    Returns, with tool_id and url None:\n    - one phase record per phase number met in the ticket rows: roadmap_id \"P<n>\", kind PHASE, title the row's phase_title without its leading \"P<n>: \", parent None, milestone \"P<n>\";\n    - one epic record per epic: roadmap_id and title split from the row's epic (\"E1.1 Setup\" gives E1.1 and Setup), kind EPIC, parent \"P<n>\", milestone \"P<n>\";\n    - one ticket record per row: roadmap_id the row id, kind TICKET, title the row title, parent its epic id, blocked_by its prerequisites in graph order, milestone \"P<n>\".\n    The order is every phase by number, then every epic by its two numbers, then every ticket by phase then number. For the sample this gives P1, P2, E1.1, E1.2, E2.1, T1.01, T1.02, T1.03, T1.04, T2.01, T2.02 (11 records).\n    Raises:\n    - SEBoardCreationRoadmapMissing when the phases folder holds no *.md page; the cause names Roadmap.PHASES_FOLDER and nothing is read further.\n    - SEBoardCreationRoadmapMalformed when a ticket row has no epic, when a prerequisite is no ticket row, or when Roadmap raises SETicketRoadmapUnreadable (a page or the graph unreadable, or a row missing from the graph). The cause lists each fault with its page or the graph file.",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "BoardFile: read and write .hscaffold/board.json",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/board/board/file/__init__.py",
      "src/hscaffold/module/board/board/file/file.py"
    ],
    "brief": "Build `BoardFile`, the one class that reads and writes the tracked board file, so that K03's tests pass. Specifications:\n- [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md): 'Files written' and error flow 8a.\n- [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md): 'Where it is stored' and 'Format and validation'.\n- [BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md).\n- The [platforms](docs/specs/05-non-functional/platforms.md) and [security](docs/specs/05-non-functional/security.md) budgets: the bytes are identical on Windows, macOS and Linux, and no content or secret is logged.\n\nFollow AGENT.md: one class per entity, so reading and writing are methods of `BoardFile`. Open files with `encoding=\"utf-8\"` and `newline=\"\\n\"` on writing. Use the two banners and Google docstrings. Log `ERROR` just before each raise with only the path and `type(error).__name__`, and keep the cause with `from error`. Keep constants as `ClassVar`s. Tests: `tests/module/board/board/file/test_file.py` (K03).\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.board.record.record` (built by K07): class BoardRecord(BaseModel), with fields roadmap_id: str (alias \"roadmap-id\"), kind: BoardItemKind, title: str, tool_id: Optional[str] = None (alias \"tool-id\"), url: Optional[str] = None, parent: Optional[str] = None, blocked_by: List[str] = [] (alias \"blocked-by\"), milestone: Optional[str] = None. It is frozen, with extra keys forbidden and validation by alias or by name.\n\nModule `hscaffold.model.module.board.register.register` (built by K07): class BoardRegister(BaseModel), with fields url: Optional[str] = None and items: List[BoardRecord] = [], and the methods find(roadmap_id: str) -> Optional[BoardRecord], added(record: BoardRecord) -> BoardRegister and located(url: Optional[str]) -> BoardRegister. Every item must have a tool_id, and roadmap ids are unique.\n\nModule `hscaffold.module.board.board.exception` (built by K08, from `board_creation_errors.py`): SEBoardCreationFileInvalid(SEBoardCreationError) with EXIT_CODE ExitCode.FAILURE, and SEBoardCreationFileUnwritable(SEBoardCreationError) with EXIT_CODE ExitCode.FAILURE. Each is built with (cause: str, action: str).\n\nModule `hscaffold.module.board.board.file.file` (file `src/hscaffold/module/board/board/file/file.py`):\n\nclass BoardFile: reads and writes the tracked board file.\n  PATH: ClassVar[str] = \".hscaffold/board.json\"\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  def path(self) -> Path: root / PATH\n  def read(self) -> BoardRegister\n    A missing file gives BoardRegister(). Otherwise the file is read as UTF-8 and validated with BoardRegister.model_validate(json.loads(text)).\n    Raises SEBoardCreationFileInvalid when the file cannot be read, is not JSON, or does not validate. The cause names PATH and the error type, never the content.\n  def write(self, register: BoardRegister) -> None\n    Creates the parent folder, then writes json.dumps(register.model_dump(mode=\"json\", by_alias=True), indent=2, ensure_ascii=False) + \"\\n\" in UTF-8 with LF line ends on every system (newline=\"\\n\").\n    Raises SEBoardCreationFileUnwritable on OSError. The cause names PATH.",
    "done_when": "`uv run pytest tests/module/board/board/file -n 2` passes. So do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/board` and `uv run mypy src/hscaffold/module/board/board`.",
    "interface": "Module `hscaffold.model.module.board.record.record` (built by K07): class BoardRecord(BaseModel), with fields roadmap_id: str (alias \"roadmap-id\"), kind: BoardItemKind, title: str, tool_id: Optional[str] = None (alias \"tool-id\"), url: Optional[str] = None, parent: Optional[str] = None, blocked_by: List[str] = [] (alias \"blocked-by\"), milestone: Optional[str] = None. It is frozen, with extra keys forbidden and validation by alias or by name.\n\nModule `hscaffold.model.module.board.register.register` (built by K07): class BoardRegister(BaseModel), with fields url: Optional[str] = None and items: List[BoardRecord] = [], and the methods find(roadmap_id: str) -> Optional[BoardRecord], added(record: BoardRecord) -> BoardRegister and located(url: Optional[str]) -> BoardRegister. Every item must have a tool_id, and roadmap ids are unique.\n\nModule `hscaffold.module.board.board.exception` (built by K08, from `board_creation_errors.py`): SEBoardCreationFileInvalid(SEBoardCreationError) with EXIT_CODE ExitCode.FAILURE, and SEBoardCreationFileUnwritable(SEBoardCreationError) with EXIT_CODE ExitCode.FAILURE. Each is built with (cause: str, action: str).\n\nModule `hscaffold.module.board.board.file.file` (file `src/hscaffold/module/board/board/file/file.py`):\n\nclass BoardFile: reads and writes the tracked board file.\n  PATH: ClassVar[str] = \".hscaffold/board.json\"\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  def path(self) -> Path: root / PATH\n  def read(self) -> BoardRegister\n    A missing file gives BoardRegister(). Otherwise the file is read as UTF-8 and validated with BoardRegister.model_validate(json.loads(text)).\n    Raises SEBoardCreationFileInvalid when the file cannot be read, is not JSON, or does not validate. The cause names PATH and the error type, never the content.\n  def write(self, register: BoardRegister) -> None\n    Creates the parent folder, then writes json.dumps(register.model_dump(mode=\"json\", by_alias=True), indent=2, ensure_ascii=False) + \"\\n\" in UTF-8 with LF line ends on every system (newline=\"\\n\").\n    Raises SEBoardCreationFileUnwritable on OSError. The cause names PATH.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "BoardCreation: the flow of hscaffold board create",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/board/board/creation/__init__.py",
      "src/hscaffold/module/board/board/creation/creation.py"
    ],
    "brief": "Build `BoardCreation`, the flow of `hscaffold board create`, so that K05's tests pass. Specifications:\n- [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md): main flow, alternative flows 5a and 6a, error flows 2a, 3b, 3c, 6c and 8a.\n- [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md): never an item twice.\n- [BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md).\n- [BR-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) and [REQ-T04-05](docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md). The adapter keeps its own columns: this ticket passes no mapping and moves no card, as the mapping is T6.02's.\n- [REQ-T04-06](docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md).\n- [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md).\n- The [project-management interface](docs/technical/interfaces/pm-tool.md#operations): read `src/hscaffold/extension/adapter/pm/tool.py`.\n- The [reliability](docs/specs/05-non-functional/reliability-and-repeatability.md) and [security](docs/specs/05-non-functional/security.md) budgets: a failed run resumes, and no credential is printed, logged or written.\n\nSubclass `BoardFlow` (`src/hscaffold/module/board/flow.py`). Do not hand the logger to `super().__init__`: store it yourself. Print through `self.console.line(LineKind..., text)` (LineKind from `hscaffold.core.terminal.output.theme.enums`), as `src/hscaffold/module/board/branch/prune/prune.py` does. Follow AGENT.md:\n- no logic at module level, constants as `ClassVar`s;\n- `match`/`case` on enums;\n- `DEBUG`, `INFO`, `WARNING` and `ERROR` logs at the right levels, lazy, with an `ERROR` just before each raise;\n- `raise ... from error`;\n- the message lines rule.\n\nIt is a plain flow, not a runnable: no process is started. Tests: `tests/module/board/board/creation/` (K05).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.board.board.creation.creation` (file `src/hscaffold/module/board/board/creation/creation.py`):\n\nclass BoardCreation(BoardFlow): BoardFlow is from hscaffold.module.board.flow; its harness() loads harness.yaml and raises SEBoardConfigRefused or SEBoardModuleOff.\n  NO_TOOL_LINE: ClassVar[str] = \"No project-management tool is set: the roadmap stays in files only.\"\n  DRY_RUN_LINE: ClassVar[str] = \"Dry run: {phases} phases, {epics} epics and {tickets} tickets would be created, and nothing was written.\"\n  CREATED_LINE: ClassVar[str] = \"Created {created} items, {existing} already there, {linked} links made.\"\n  BOARD_LINE: ClassVar[str] = \"Board: {url}\"\n  CREDENTIALS_ACTION: ClassVar[str] = \"Set the credential of {adapter} with hscaffold credentials set.\"\n  def __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None) -> None\n    Attributes: dry_run: bool; adapter: Optional[ProjectToolAdapter] (when None, built in create() with AdapterLookup().project_tool(config) of hscaffold.extension.adapter.lookup.lookup); outline: BoardOutline (new BoardOutline(root) when None); board_file: BoardFile (new BoardFile(root) when None); created: int = 0; existing: int = 0; linked: int = 0.\n  def create(self) -> ExitCode  (sync; ExitCode from hscaffold.core.exception.enums)\n    The steps, in order:\n    1. config = self.harness().\n    2. When config.project_management.tool is ProjectManagementTool.NONE, print NO_TOOL_LINE (LineKind.INFORMATION) and return ExitCode.SUCCESS. No adapter call is made and nothing is read or written.\n    3. Call adapter.check_access(). SEProjectToolUnauthorizedError raises SEBoardCreationToolRefused, whose action is CREDENTIALS_ACTION with the adapter's ID. Any other SEProjectToolError raises SEBoardCreationToolFailed. No secret is printed.\n    4. records = outline.records(), which may raise SEBoardCreationRoadmapMissing or SEBoardCreationRoadmapMalformed. Then register = board_file.read(). The missing records are those that register.find() does not hold, and existing = the count of the others.\n    5. With dry_run, print DRY_RUN_LINE with the counts per kind of the missing records and return ExitCode.SUCCESS. There is no write call (no ensure_project, ensure_milestone, create_item, link, move_item, update_item, close_item, ensure_labels, assign or remove_label) and no file is written.\n    6. Call adapter.ensure_project(). A Degradation is printed as LineKind.WARNING and the run goes on.\n    7. For each missing record, in outline order:\n       - for a phase, when PmCapability.MILESTONES is in adapter.CAPABILITIES, call adapter.ensure_milestone(roadmap_id) first;\n       - call adapter.create_item(kind, roadmap_id, f\"{roadmap_id} {title}\", body, [], milestone), where milestone is the record's milestone when the tool has MILESTONES and None otherwise, and body is a plain text built from the record that holds no credential;\n       - link a record with a parent through adapter.link(LinkKind.PARENT, child tool_id, parent tool_id);\n       - link a ticket through adapter.link(LinkKind.BLOCKED_BY, ticket tool_id, prerequisite tool_id) for each prerequisite already in the register. Each ItemLink adds 1 to linked, and a Degradation is printed as LineKind.WARNING;\n       - add the record, with the item's tool_id and url, to the register with added(), write it at once with board_file.write(), and add 1 to created.\n       A Degradation returned by create_item, or any SEProjectToolError, stops the loop: the register already written keeps the items created so far, and SEBoardCreationToolFailed is raised from the error, its cause naming the failing operation.\n    8. Write register.located(adapter.board_url()), print CREATED_LINE (LineKind.DONE) and BOARD_LINE when the url is not None, then return ExitCode.SUCCESS.\n    Raises: SEBoardConfigRefused, SEBoardModuleOff, SEBoardCreationToolRefused, SEBoardCreationToolFailed, SEBoardCreationRoadmapMissing, SEBoardCreationRoadmapMalformed, SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable.\n\nModules this flow uses:\n- hscaffold.module.board.board.outline.outline.BoardOutline(root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None), with records() -> List[BoardRecord]. For SampleRoadmap the order is P1, P2, E1.1, E1.2, E2.1, T1.01, T1.02, T1.03, T1.04, T2.01, T2.02.\n- hscaffold.module.board.board.file.file.BoardFile(root: Path, logger: Optional[Logger] = None), with PATH = \".hscaffold/board.json\", path() -> Path, read() -> BoardRegister and write(register: BoardRegister) -> None.\n- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone.\n- hscaffold.model.module.board.register.register.BoardRegister: url and items, with find(roadmap_id) -> Optional[BoardRecord], added(record) -> BoardRegister and located(url) -> BoardRegister.\n- hscaffold.module.board.board.exception: SEBoardCreationError, SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable, SEBoardCreationRoadmapMalformed, SEBoardCreationRoadmapMissing, SEBoardCreationToolFailed and SEBoardCreationToolRefused, each built with (cause, action).\n- hscaffold.extension.adapter.pm.tool.ProjectToolAdapter(project: Optional[ProjectManagementConfig] = None, mapping: Optional[ColumnMapping] = None, logger: Optional[Logger] = None), with its abstract operations; BoardItem, ItemLink, ProjectBoard, AccessCheck and Degradation from hscaffold.model.extension.adapter.pm.*; BoardItemKind, LinkKind and PmCapability from hscaffold.model.extension.adapter.pm.enums; SEProjectToolError and its subclasses from hscaffold.model.extension.adapter.pm.exception.\n\nTest helper `tests/module/board/board/creation/stand_in_tool.py`:\nclass StandInTool(ProjectToolAdapter): ID \"stand-in\", DISPLAY_NAME \"Stand-in\", CAPABILITIES with every PmCapability.\n  __init__(self, fail_on_create: Optional[int] = None, refuse_access: bool = False, token: str = \"stand-in-secret-token\")\n  Attributes:\n  - items: Dict[str, BoardItem], by roadmap id; tool ids are \"#1\", \"#2\" and so on, in creation order;\n  - writes: List[str], the names of the write operations called;\n  - links: List[Tuple[LinkKind, str, str]].\n  Behaviour: create_item returns the existing item when the roadmap id is known. The n-th create_item raises SEProjectToolRefusedError when n == fail_on_create. check_access raises SEProjectToolUnauthorizedError when refuse_access is set. board_url returns \"https://stand-in.example/board\".",
    "done_when": "`uv run pytest tests/module/board -n 2` passes. So do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board` and `uv run mypy src/hscaffold/module/board`.",
    "interface": "Module `hscaffold.module.board.board.creation.creation` (file `src/hscaffold/module/board/board/creation/creation.py`):\n\nclass BoardCreation(BoardFlow): BoardFlow is from hscaffold.module.board.flow; its harness() loads harness.yaml and raises SEBoardConfigRefused or SEBoardModuleOff.\n  NO_TOOL_LINE: ClassVar[str] = \"No project-management tool is set: the roadmap stays in files only.\"\n  DRY_RUN_LINE: ClassVar[str] = \"Dry run: {phases} phases, {epics} epics and {tickets} tickets would be created, and nothing was written.\"\n  CREATED_LINE: ClassVar[str] = \"Created {created} items, {existing} already there, {linked} links made.\"\n  BOARD_LINE: ClassVar[str] = \"Board: {url}\"\n  CREDENTIALS_ACTION: ClassVar[str] = \"Set the credential of {adapter} with hscaffold credentials set.\"\n  def __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None) -> None\n    Attributes: dry_run: bool; adapter: Optional[ProjectToolAdapter] (when None, built in create() with AdapterLookup().project_tool(config) of hscaffold.extension.adapter.lookup.lookup); outline: BoardOutline (new BoardOutline(root) when None); board_file: BoardFile (new BoardFile(root) when None); created: int = 0; existing: int = 0; linked: int = 0.\n  def create(self) -> ExitCode  (sync; ExitCode from hscaffold.core.exception.enums)\n    The steps, in order:\n    1. config = self.harness().\n    2. When config.project_management.tool is ProjectManagementTool.NONE, print NO_TOOL_LINE (LineKind.INFORMATION) and return ExitCode.SUCCESS. No adapter call is made and nothing is read or written.\n    3. Call adapter.check_access(). SEProjectToolUnauthorizedError raises SEBoardCreationToolRefused, whose action is CREDENTIALS_ACTION with the adapter's ID. Any other SEProjectToolError raises SEBoardCreationToolFailed. No secret is printed.\n    4. records = outline.records(), which may raise SEBoardCreationRoadmapMissing or SEBoardCreationRoadmapMalformed. Then register = board_file.read(). The missing records are those that register.find() does not hold, and existing = the count of the others.\n    5. With dry_run, print DRY_RUN_LINE with the counts per kind of the missing records and return ExitCode.SUCCESS. There is no write call (no ensure_project, ensure_milestone, create_item, link, move_item, update_item, close_item, ensure_labels, assign or remove_label) and no file is written.\n    6. Call adapter.ensure_project(). A Degradation is printed as LineKind.WARNING and the run goes on.\n    7. For each missing record, in outline order:\n       - for a phase, when PmCapability.MILESTONES is in adapter.CAPABILITIES, call adapter.ensure_milestone(roadmap_id) first;\n       - call adapter.create_item(kind, roadmap_id, f\"{roadmap_id} {title}\", body, [], milestone), where milestone is the record's milestone when the tool has MILESTONES and None otherwise, and body is a plain text built from the record that holds no credential;\n       - link a record with a parent through adapter.link(LinkKind.PARENT, child tool_id, parent tool_id);\n       - link a ticket through adapter.link(LinkKind.BLOCKED_BY, ticket tool_id, prerequisite tool_id) for each prerequisite already in the register. Each ItemLink adds 1 to linked, and a Degradation is printed as LineKind.WARNING;\n       - add the record, with the item's tool_id and url, to the register with added(), write it at once with board_file.write(), and add 1 to created.\n       A Degradation returned by create_item, or any SEProjectToolError, stops the loop: the register already written keeps the items created so far, and SEBoardCreationToolFailed is raised from the error, its cause naming the failing operation.\n    8. Write register.located(adapter.board_url()), print CREATED_LINE (LineKind.DONE) and BOARD_LINE when the url is not None, then return ExitCode.SUCCESS.\n    Raises: SEBoardConfigRefused, SEBoardModuleOff, SEBoardCreationToolRefused, SEBoardCreationToolFailed, SEBoardCreationRoadmapMissing, SEBoardCreationRoadmapMalformed, SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable.\n\nModules this flow uses:\n- hscaffold.module.board.board.outline.outline.BoardOutline(root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None), with records() -> List[BoardRecord]. For SampleRoadmap the order is P1, P2, E1.1, E1.2, E2.1, T1.01, T1.02, T1.03, T1.04, T2.01, T2.02.\n- hscaffold.module.board.board.file.file.BoardFile(root: Path, logger: Optional[Logger] = None), with PATH = \".hscaffold/board.json\", path() -> Path, read() -> BoardRegister and write(register: BoardRegister) -> None.\n- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone.\n- hscaffold.model.module.board.register.register.BoardRegister: url and items, with find(roadmap_id) -> Optional[BoardRecord], added(record) -> BoardRegister and located(url) -> BoardRegister.\n- hscaffold.module.board.board.exception: SEBoardCreationError, SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable, SEBoardCreationRoadmapMalformed, SEBoardCreationRoadmapMissing, SEBoardCreationToolFailed and SEBoardCreationToolRefused, each built with (cause, action).\n- hscaffold.extension.adapter.pm.tool.ProjectToolAdapter(project: Optional[ProjectManagementConfig] = None, mapping: Optional[ColumnMapping] = None, logger: Optional[Logger] = None), with its abstract operations; BoardItem, ItemLink, ProjectBoard, AccessCheck and Degradation from hscaffold.model.extension.adapter.pm.*; BoardItemKind, LinkKind and PmCapability from hscaffold.model.extension.adapter.pm.enums; SEProjectToolError and its subclasses from hscaffold.model.extension.adapter.pm.exception.\n\nTest helper `tests/module/board/board/creation/stand_in_tool.py`:\nclass StandInTool(ProjectToolAdapter): ID \"stand-in\", DISPLAY_NAME \"Stand-in\", CAPABILITIES with every PmCapability.\n  __init__(self, fail_on_create: Optional[int] = None, refuse_access: bool = False, token: str = \"stand-in-secret-token\")\n  Attributes:\n  - items: Dict[str, BoardItem], by roadmap id; tool ids are \"#1\", \"#2\" and so on, in creation order;\n  - writes: List[str], the names of the write operations called;\n  - links: List[Tuple[LinkKind, str, str]].\n  Behaviour: create_item returns the existing item when the roadmap id is known. The n-th create_item raises SEProjectToolRefusedError when n == fail_on_create. check_access raises SEProjectToolUnauthorizedError when refuse_access is set. board_url returns \"https://stand-in.example/board\".",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "CreateCommand and its registration in the board group",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K11"
    ],
    "files": [
      "src/hscaffold/command/board/create.py",
      "src/hscaffold/command/board/board.py"
    ],
    "brief": "Add `hscaffold board create [--dry-run]`, so that K06's tests pass. Specifications: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) ('Commands and configuration') and [REQ-T04-06](docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md). Layout: [repository layout](docs/specs/03-technical/repository-layout.md). Write `src/hscaffold/command/board/create.py` on the model of `src/hscaffold/command/board/release.py`. AGENT.md's top section applies:\n- Typer only in `command/`;\n- a command class holds no logic: no branch, loop, `try`, `with` or comprehension;\n- nothing reads `sys.argv`.\n\nIn `src/hscaffold/command/board/board.py`, build `CreateCommand()` in `BoardCommand.__init__`, list it under `Attributes:`, and register it in the `board` group in `register()`. Change nothing else there.\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.board.create` (file `src/hscaffold/command/board/create.py`):\n\nclass CreateCommand(LifecycleCommand): LifecycleCommand is from hscaffold.command.lifecycle.lifecycle. The command class of `hscaffold board create`, which holds no logic.\n  NAME: ClassVar[str] = \"create\"\n  HELP: ClassVar[str] = \"Create the board of the roadmap on the project-management tool, each item once.\"\n  DRY_RUN_HELP: ClassVar[str] = \"Print how many items would be created, and write nothing.\"\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def callback(self) -> Callable[..., None]: returns the bound create method.\n  def register(self, app: typer.Typer) -> None: app.command(name=NAME, help=HELP)(self.create).\n  def create(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None\n    Body: code = BoardCreation(self._roots().project, dry_run).create(), then self._leave(ctx, code).\n\nModule `hscaffold.command.board.board`: class BoardCommand gains the attribute create: CreateCommand, built in __init__ with CreateCommand(), and register() calls self.create.register(group) beside self.branches.register(group). Everything else is unchanged.\n\nUsed module: `hscaffold.module.board.board.creation.creation.BoardCreation(root: Path, dry_run: bool = False, console=None, adapter=None, outline=None, board_file=None, logger=None)`, whose create() -> ExitCode returns ExitCode.SUCCESS and prints \"No project-management tool is set: the roadmap stays in files only.\" when project-management.tool is none. Its SEBoardError errors carry an EXIT_CODE that LifecycleCommand turns into the exit code.",
    "done_when": "`uv run pytest tests/command/board -n 2` passes. So do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/command/board` and `uv run mypy src/hscaffold/command/board`. `uv run hscaffold board --help` lists `create`.",
    "interface": "Module `hscaffold.command.board.create` (file `src/hscaffold/command/board/create.py`):\n\nclass CreateCommand(LifecycleCommand): LifecycleCommand is from hscaffold.command.lifecycle.lifecycle. The command class of `hscaffold board create`, which holds no logic.\n  NAME: ClassVar[str] = \"create\"\n  HELP: ClassVar[str] = \"Create the board of the roadmap on the project-management tool, each item once.\"\n  DRY_RUN_HELP: ClassVar[str] = \"Print how many items would be created, and write nothing.\"\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def callback(self) -> Callable[..., None]: returns the bound create method.\n  def register(self, app: typer.Typer) -> None: app.command(name=NAME, help=HELP)(self.create).\n  def create(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None\n    Body: code = BoardCreation(self._roots().project, dry_run).create(), then self._leave(ctx, code).\n\nModule `hscaffold.command.board.board`: class BoardCommand gains the attribute create: CreateCommand, built in __init__ with CreateCommand(), and register() calls self.create.register(group) beside self.branches.register(group). Everything else is unchanged.\n\nUsed module: `hscaffold.module.board.board.creation.creation.BoardCreation(root: Path, dry_run: bool = False, console=None, adapter=None, outline=None, board_file=None, logger=None)`, whose create() -> ExitCode returns ExitCode.SUCCESS and prints \"No project-management tool is set: the roadmap stays in files only.\" when project-management.tool is none. Its SEBoardError errors carry an EXIT_CODE that LifecycleCommand turns into the exit code.",
    "wave": 5
  },
  {
    "id": "K13",
    "title": "READMEs of module/board, model/module/board and command",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/model/module/board/README.md",
      "src/hscaffold/command/README.md"
    ],
    "brief": "Update the READMEs of the three folders whose code this ticket changes (TKT-29), in the shape of the `readme` skill (`.claude/skills/readme/`).\n- `src/hscaffold/module/board/README.md`:\n  - move T6.01 from 'What the roadmap will deliver' to 'What is built', with its real paths `board/outline/`, `board/file/`, `board/creation/` and `board/exception/`, and `command/board/create.py`;\n  - add a section on how `board create` works: the steps of `BoardCreation`, phases then epics then tickets, each item recorded at once in `.hscaffold/board.json` so that a failed run resumes and never creates twice, `--dry-run`, and the 'no tool' case;\n  - extend the Mermaid flowchart and the class diagram;\n  - update the Structure tree and the Testing section, `tests/module/board/board/`;\n  - say plainly that the column mapping, the first column and the local cache are T6.02's.\n- `src/hscaffold/model/module/board/README.md`: add `record/` (`BoardRecord`) and `register/` (`BoardRegister`), their fields with their kebab-case keys, and their exceptions.\n- `src/hscaffold/command/README.md`: add `hscaffold board create [--dry-run]` and `command/board/create.py`.\n\nNo graph is drawn, and no `.graphify/` folder is touched (TKT-29, TKT-16). Every link is relative and works. Specifications to link: [UC-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [BR-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [BR-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), [REQ-T04-06](docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md) and [the project-management interface](docs/technical/interfaces/pm-tool.md). Write in plain British English, with no em dash. `src/hscaffold/command/README.md` is held by the open ticket T6.08, so this ticket starts only once T6.08 is done.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` each print nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
