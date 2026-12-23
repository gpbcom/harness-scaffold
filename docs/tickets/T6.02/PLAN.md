# 🎫 T6.02: Cards moved as tickets progress

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T04-05](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)
- [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
- [🔀 FL-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md)
- [🗃️ E-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [Project-management tool interface](../../technical/interfaces/pm-tool.md#operations)
- [🖥️ S-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
- [📏 BR-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md)
<!-- /ticket:specs -->

## 📑 Summary

T6.02 is planned as 16 tasks in three layers. In the model layer, `project-management.columns` becomes an optional section of `harness.yaml` with the six default column names, and `board.close-done` is a new optional section that defaults to true. The untracked board cache, its entries and its pending moves are models, and the move outcomes and ticket steps are enums. In the module layer, `module/board/column/` maps each state to the tool's column and works out an epic's or a phase's column from its children. `module/board/move/` holds the cache file in the Git folder, the replay of pending moves, the moves of the epic and the phase, the closing of what is done and `BoardMove`. `BoardMove` is the one call each ticket command makes: `step(ticket_id, TicketStep)`. It never raises and never writes a tracked file, and it keeps a move pending when the tool is down. Wave 1 has six test-writer tasks (K01-K06). Wave 2 onwards has seven implementer tasks (K07-K13), each depending on its tests and on the interfaces it builds on. Three doc-writer tasks come last (K14-K16): the READMEs of `module/board`, `model/core/config` and `model/module/board`, and `docs/technical/configuration.md`. The calls to `BoardMove.step` from the plan, run and finish commands are not wired in this plan. Changing `module/ticket/run/` would need its README, `src/hscaffold/module/ticket/README.md`, which T5.24 holds (see the assumptions). No message from the user was relayed to this planner.

## 🧐 Assumptions

- `hscaffold board sync` is not built: the roadmap row names only the moves of the ticket commands and lists no command file, although UC-F6-02 names `sync` (Proposed) and the row of T6.14 says "The full sync stays for a missed move". A pending move is replayed by the next move only. **The person should decide which ticket builds `sync` before the plan is approved.**
- The cache path `.git/hscaffold/board-items.json`, the column keys (`backlog`, `ready`, `planned`, `running`, `in-review`, `done`), the default column names, the time limit of 10 seconds and the setting `board.close-done` (default `true`) are Proposed in the specifications and are followed as written.
- A missing or damaged cache is written again from what the repository and the tool give for the items being moved; the full rebuild of UC-F6-02 (error flow 5a) is the one of `sync`, which is not built here.
- The roadmap does not say which ticket command step sees the merge. The Done move is made by a step of the ticket commands that reads the pull request as merged through the Git host adapter; no agent moves a card.
- A new item's first column (Backlog or Ready, E-F6-01 lifecycle) is taken to belong to this ticket, as the column mapping is, although its row does not list the folder of `board create`.
- The calls from the ticket commands are not wired in this plan. That means the plan move in `TicketPlanning`, the run-started move in `TicketRun` and the pull-request and merged moves of the finish. Changing `src/hscaffold/module/ticket/run/` would make `src/hscaffold/module/ticket/README.md` a file this plan must own (TKT-29, `check_plan.py`), and T5.24 holds that README. The planner may never give a task a file another ticket holds. The plan delivers `BoardMove.step(ticket_id, TicketStep)` as the one call each command makes. A plan change, or a follow-up once T5.24 is merged, adds the four calls and the run-journal entry of a failed move (UC-F6-02 4a). `module/ticket/finish/` (T5.10) is not in this checkout's working tree either. **The person should decide before approving.**
- Acceptance criteria 1 and 3 are therefore tested through `BoardMove.step` and `BoardMove.move`, against stand-in tools per adapter id. They are not tested through a real `ticket run`.
- `project-management.columns` is an optional sub-section of `project-management`, absent unless written (as `rules`, `specs` and `team` are), so existing `harness.yaml` files load and are written unchanged. Its six default names (Backlog, Ready, Planned, Running, In review, Done) apply when it is absent (REQ-T04-05, Proposed).
- `board.close-done` is a new optional top-level `board` section, absent unless written, defaulting to true (UC-F6-02, Proposed, followed as written).
- The cache is `<git-dir>/hscaffold/board-items.json`. The Git folder is found as `ClaimFile` finds it, a worktree's `gitdir:` line included. A missing or damaged cache is started empty, with a warning. The full rebuild of UC-F6-02 5a is the one of `board sync`, which is not built here.
- The 10-second time limit of a move (UC-F6-02, Proposed) is the adapters' own clients' limit: the adapter interface is synchronous, and `BoardMove` adds none.
- "Reported once" is taken to mean one console line per failed move of the ticket. A pending move that fails again on replay is logged at WARNING and not printed again.
- A move to the state the cache already holds, with nothing pending for the ticket, makes no call and returns `unchanged`, so a second run changes nothing (reliability budget).
- A `Degradation` returned by `move_item` (a tool without transitions) records the state in the cache as if moved, and is printed once as a warning.
- When working out the column of a parent, a child with no cache entry counts as Backlog.
- A ticket whose Done move went pending is not closed until the move succeeds. A refused close is reported and not queued: UC-F6-02 7a leaves it to `sync`, which is not built here.
- Whether a mapped column exists is checked with `check_columns` before each move. An `SEProjectToolColumnError` of `move_item` is treated the same way.
- Only the four steps the ticket names (plan written, run started, pull request open, merged) get a `TicketStep`. The fix-start move from In review back to Running (E-F6-01 Lifecycle) and the Backlog-to-Ready moves of BR-F6-07 (T6.14) are left out.
- The first column of a newly created item (TICKET.md, assumption 5) is not built. No acceptance criterion covers it, and it would change T6.01's `BoardCreation` and its tests. The person may ask for it in a plan change.
- No user request was relayed to this planner, and nothing was changed for one (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K08](#k08), [K09](#k09) | 3 of 3 |
| 3 | [K10](#k10), [K11](#k11), [K15](#k15), [K16](#k16) | 4 of 4 |
| 4 | [K12](#k12) | 1 of 1 |
| 5 | [K13](#k13) | 1 of 1 |
| 6 | [K14](#k14) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the project-management.columns section of harness.yaml | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests: the board section of harness.yaml and its close-done setting | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Tests: the board cache models and the move enums | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests: the column mapping and the column of a parent | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K05](#k05) Tests: the moves of a card, its parents, its closing and the pending replay | 🧪 test-writer | none | [K12](#k12), [K13](#k13) |
| 1 | [K06](#k06) Tests: the untracked cache file and the move errors | 🧪 test-writer | none | [K11](#k11) |
| 2 | [K07](#k07) Build the project-management.columns section | 🐍 implementer | [K01](#k01) | [K10](#k10), [K15](#k15) |
| 2 | [K08](#k08) Build the board section and board.close-done | 🐍 implementer | [K02](#k02) | [K15](#k15), [K13](#k13) |
| 2 | [K09](#k09) Build the board cache models and the move enums | 🐍 implementer | [K03](#k03) | [K11](#k11), [K16](#k16), [K12](#k12) |
| 3 | [K10](#k10) Build the column mapping and the column of a parent | 🐍 implementer | [K04](#k04), [K07](#k07) | [K12](#k12), [K13](#k13), [K14](#k14) |
| 3 | [K11](#k11) Build the untracked cache file and the move errors | 🐍 implementer | [K06](#k06), [K09](#k09) | [K12](#k12), [K13](#k13), [K14](#k14) |
| 3 | [K15](#k15) Configuration docs: project-management.columns and board.close-done | 📝 doc-writer | [K07](#k07), [K08](#k08) | none |
| 3 | [K16](#k16) README of the board models: the cache and the move enums | 📝 doc-writer | [K09](#k09) | none |
| 4 | [K12](#k12) Build the pending replay, the parent moves and the closing | 🐍 implementer | [K05](#k05), [K09](#k09), [K10](#k10), [K11](#k11) | [K13](#k13), [K14](#k14) |
| 5 | [K13](#k13) Build BoardMove, the one call each ticket command makes | 🐍 implementer | [K05](#k05), [K08](#k08), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14) |
| 6 | [K14](#k14) README of the board module: columns and moves | 📝 doc-writer | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the project-management.columns section of harness.yaml"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the board section of harness.yaml and its close-done setting"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the board cache models and the move enums"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the column mapping and the column of a parent"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the moves of a card, its parents, its closing and the pending replay"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: the untracked cache file and the move errors"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Build the project-management.columns section"]:::implementer
    K08["K08 · 🐍 implementer<br/>Build the board section and board.close-done"]:::implementer
    K09["K09 · 🐍 implementer<br/>Build the board cache models and the move enums"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Build the column mapping and the column of a parent"]:::implementer
    K11["K11 · 🐍 implementer<br/>Build the untracked cache file and the move errors"]:::implementer
    K15["K15 · 📝 doc-writer<br/>Configuration docs: project-management.columns and board.close-done"]:::doc_writer
    K16["K16 · 📝 doc-writer<br/>README of the board models: the cache and the move enums"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Build the pending replay, the parent moves and the closing"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Build BoardMove, the one call each ticket command makes"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K14["K14 · 📝 doc-writer<br/>README of the board module: columns and moves"]:::doc_writer
  end
  K01 --> K07
  K02 --> K08
  K03 --> K09
  K04 --> K10
  K07 --> K10
  K06 --> K11
  K09 --> K11
  K07 --> K15
  K08 --> K15
  K09 --> K16
  K05 --> K12
  K09 --> K12
  K10 --> K12
  K11 --> K12
  K05 --> K13
  K08 --> K13
  K10 --> K13
  K11 --> K13
  K12 --> K13
  K10 --> K14
  K11 --> K14
  K12 --> K14
  K13 --> K14
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the project-management.columns section of harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/pm/column/test_config.py`
- `tests/model/core/config/pm/test_config.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/core/config/pm/column/test_config.py tests/model/core/config/pm/test_config.py` collects the tests. The only collection error allowed is the import of `hscaffold.model.core.config.pm.column` (not written yet), which is reported. `uv run ruff check` passes on both files.

**Brief:**

Write the tests of the new `project-management.columns` section of `harness.yaml`, and of the new `columns` field of `ProjectManagementConfig`, before the code exists. They follow REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md): one entry per state, under the keys `backlog`, `ready`, `planned`, `running`, `in-review` and `done`. Each entry is a non-empty name. An unknown state is refused. With no mapping, the six default names are used. They also follow BR-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md): two states mapped to one column are allowed.

- In `tests/model/core/config/pm/column/test_config.py`, write one `TestProjectManagementColumnsConfig` class with the six model tests of AGENT.md (Tests): `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Build the model with `model_validate` on kebab-case keys. Parametrise the bad values (an empty string, a blank string, a bool, an int, a list) per field, and assert the exact `SEProjectManagementColumnsConfigInvalid<Field>` exception. Also cover these cases:
  - two states with the same column are accepted;
  - the unknown key `review` raises `SEHarnessConfigUnknownKey`;
  - `model_dump(by_alias=True)` writes `in-review`.
- In the existing `tests/model/core/config/pm/test_config.py`, add tests to its existing class:
  - a section without `columns` gives `columns` None;
  - a `columns` mapping is validated into a `ProjectManagementColumnsConfig`;
  - a bad entry inside it raises its field exception.
  Keep every existing test unchanged.

Rules: AGENT.md (Tests, Pydantic models, Names D38). There is one `Test<Subject>` class per file and no `__init__.py`. Tests are named as sentences. Read `tests/model/core/config/pm/test_config.py` and `src/hscaffold/model/core/config/harness_section.py` first. The specification pages are read-only.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.pm.column.config`:
- `class ProjectManagementColumnsConfig(HarnessSection)`. `HarnessSection` comes from `hscaffold.model.core.config.harness_section`: kebab-case keys (D38), unknown keys refused, frozen, defaults validated.
  - `SECTION: ClassVar[str] = "project-management.columns"`
  - `backlog: str = Field(default="Backlog", description=...)`, key `backlog`
  - `ready: str = Field(default="Ready", ...)`, key `ready`
  - `planned: str = Field(default="Planned", ...)`, key `planned`
  - `running: str = Field(default="Running", ...)`, key `running`
  - `in_review: str = Field(default="In review", ...)`, key `in-review`
  - `done: str = Field(default="Done", ...)`, key `done`
  - Validators `validate_backlog`, `validate_ready`, `validate_planned`, `validate_running`, `validate_in_review` and `validate_done`, each `@field_validator(<field>, mode="before")` with the signature `(cls, value: JsonValue) -> JsonValue`:
    - `None` gives the field's default;
    - a string is stripped;
    - a non-string (a `bool` included) or an empty or blank string raises `SEProjectManagementColumnsConfigInvalid<Field>`. Its cause is `"Invalid project-management.columns.<key>: {value!r}."` and its action `"Must be a non-empty column name."`.
  - Two states may name the same column. An unknown key such as `review` raises `SEHarnessConfigUnknownKey`, from `hscaffold.model.core.config.harness.config.exception`, through `HarnessSection.validate_keys`.

Module `hscaffold.model.core.config.pm.column.exception` re-exports, in a sorted `__all__`, the classes of `project_management_columns_config_exceptions.py`:
- `SEInvalidProjectManagementColumnsConfigException(SEInvalidModelException)`, first. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.
- `SEProjectManagementColumnsConfigInvalidBacklog`, `SEProjectManagementColumnsConfigInvalidDone`, `SEProjectManagementColumnsConfigInvalidInReview`, `SEProjectManagementColumnsConfigInvalidPlanned`, `SEProjectManagementColumnsConfigInvalidReady` and `SEProjectManagementColumnsConfigInvalidRunning`. Each subclasses `SEInvalidProjectManagementColumnsConfigException` and is built with `(cause: str, action: str)`.

Changed: `hscaffold.model.core.config.pm.config.ProjectManagementConfig` gains `columns: Optional[ProjectManagementColumnsConfig] = Field(default=None, description="The column of each ticket state, absent unless written.")`, key `columns`. A mapping is validated as a `ProjectManagementColumnsConfig`. A section without `columns` loads as before, with `columns` None.

### <a id="k02"></a>K02: Tests: the board section of harness.yaml and its close-done setting

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/board/test_config.py`
- `tests/model/core/config/harness/config/test_config.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/core/config/board/test_config.py tests/model/core/config/harness/config/test_config.py` collects the tests. The only collection error allowed is the import of `hscaffold.model.core.config.board` (not written yet), which is reported. `uv run ruff check` passes on both files.

**Brief:**

Write the tests of the new `board` section of `harness.yaml`, with its setting `close-done` (UC-F6-02, Commands and configuration: `board.close-done`, `true` by default, closes the items of what is done; docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md). Also write the tests of the new `board` field of `HarnessConfig`.

- In `tests/model/core/config/board/test_config.py`, write one `TestBoardConfig` class with the six model tests of AGENT.md: `test_defaults` (`close_done` is True), `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (an int, `"yes"`, a list, each raising `SEBoardConfigInvalidCloseDone`), `test_rejects_unknown_keys` (raising `SEHarnessConfigUnknownKey`) and `test_round_trip` (the key `close-done` is written).
- In the existing `tests/model/core/config/harness/config/test_config.py`, add tests to its existing class:
  - a `harness.yaml` mapping without `board` gives `board` None;
  - `board: {close-done: false}` gives a `BoardConfig` with `close_done` False;
  - a bad `close-done` raises `SEBoardConfigInvalidCloseDone`.
  Keep every existing test unchanged.

Rules: AGENT.md (Tests, Pydantic models: reject anything that is not a `bool`). Read the existing `tests/model/core/config/harness/config/test_config.py` and `src/hscaffold/model/core/config/harness_section.py` first.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.board.config`:
- `class BoardConfig(HarnessSection)`. `HarnessSection` comes from `hscaffold.model.core.config.harness_section`: kebab-case keys, unknown keys refused, frozen, defaults validated.
  - `SECTION: ClassVar[str] = "board"`
  - `close_done: bool = Field(default=True, description="Whether the items of what is done are closed.")`, key `close-done`
  - `validate_close_done`, a `@field_validator("close_done", mode="before")` with the signature `(cls, value: JsonValue) -> JsonValue`: `None` gives True and a `bool` is kept. Anything else (an int, a string, a list) raises `SEBoardConfigInvalidCloseDone`, with the cause `"Invalid board.close-done: {value!r}."` and the action `"Must be true or false."`.

Module `hscaffold.model.core.config.board.exception` re-exports, in a sorted `__all__`, the classes of `board_config_exceptions.py`:
- `SEInvalidBoardConfigException(SEInvalidModelException)`, first. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.
- `SEBoardConfigInvalidCloseDone(SEInvalidBoardConfigException)`, built with `(cause: str, action: str)`.

Changed: `hscaffold.model.core.config.harness.config.config.HarnessConfig` gains `board: Optional[BoardConfig] = Field(default=None, description="The board section, absent unless written.")`, key `board`. A `harness.yaml` without `board` loads as before.

Unknown keys raise `SEHarnessConfigUnknownKey`, from `hscaffold.model.core.config.harness.config.exception`.

### <a id="k03"></a>K03: Tests: the board cache models and the move enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/board/cache/test_cache.py`
- `tests/model/module/board/cache/entry/test_entry.py`
- `tests/model/module/board/cache/pending/test_pending.py`
- `tests/model/module/board/move/test_enums.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/module/board/cache tests/model/module/board/move` collects the tests. The only collection errors allowed are the imports of `hscaffold.model.module.board.cache` and `hscaffold.model.module.board.move` (not written yet), which are reported. `uv run ruff check` passes on the four files.

**Brief:**

Write the tests of the models of the local, untracked board cache. E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) says `column` and `closed` are "In the cache only", and the cache holds the pending moves. BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) applies too. Also write the tests of the two enums of the moves. UC-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) names the steps: the plan is written, the run starts, the pull request is open, the pull request is merged.

- `tests/model/module/board/cache/entry/test_entry.py`: `TestCacheEntry`, with the six model tests. Bad roadmap ids (empty, `X1`, an int) raise `SECacheEntryInvalidRoadmapId`. An unknown column raises `SECacheEntryInvalidColumn`. A non-bool `closed` raises `SECacheEntryInvalidClosed`. The round trip writes `roadmap-id`.
- `tests/model/module/board/cache/pending/test_pending.py`: `TestPendingMove`, with the six model tests. The `state` is required and an unknown one raises `SEPendingMoveInvalidState`.
- `tests/model/module/board/cache/test_cache.py`: `TestBoardCache`, with the six model tests, plus these cases:
  - duplicate entries raise `SEBoardCacheDuplicateEntry`, and duplicate pending moves raise `SEBoardCacheDuplicatePending`;
  - `find`, `state_of` and `is_closed` on present and missing ids;
  - `moved` sets the column, keeps `closed`, adds a missing entry, removes the pending move of that id and keeps the entries sorted by roadmap id;
  - `closed_item` sets `closed`;
  - `queued` replaces an earlier pending move of the same id and puts it last;
  - every method returns a new cache and leaves the old one unchanged.
- `tests/model/module/board/move/test_enums.py`: one `TestEnums` class. It checks the exact values of `BoardMoveOutcome` and `TicketStep`, and that the values hold no underscore.

Rules: AGENT.md (Tests: the six tests of every model; Data and enums). Read `tests/model/module/board/record/test_record.py` for the style.

Interface (the tests and the code meet on it): All three models share the config of `BoardRecord` (`hscaffold.model.module.board.record.record`): `extra="forbid"`, `frozen=True`, `validate_default=True`, `alias_generator=lambda name: name.replace("_", "-")`, with read by alias and by name, and kebab-case keys written.

Module `hscaffold.model.module.board.cache.entry.entry`:
- `class CacheEntry(BaseModel)`:
  - `roadmap_id: str`, key `roadmap-id`. It is stripped and must match `BoardRecord.ROADMAP_ID_PATTERN`; anything else raises `SECacheEntryInvalidRoadmapId`.
  - `column: Optional[TicketState] = None`. `TicketState` comes from `hscaffold.model.extension.adapter.pm.enums`. A string value is turned into a `TicketState`; an unknown value or a non-string raises `SECacheEntryInvalidColumn`.
  - `closed: bool = False`. `None` gives False; a non-bool raises `SECacheEntryInvalidClosed`.
- Module `hscaffold.model.module.board.cache.entry.exception` re-exports (sorted `__all__`) the classes of `cache_entry_exceptions.py`: `SEInvalidCacheEntryException(SEInvalidModelException)` first, then `SECacheEntryInvalidClosed`, `SECacheEntryInvalidColumn` and `SECacheEntryInvalidRoadmapId`.

Module `hscaffold.model.module.board.cache.pending.pending`:
- `class PendingMove(BaseModel)`:
  - `roadmap_id: str`, key `roadmap-id`, with the same rule; a bad one raises `SEPendingMoveInvalidRoadmapId`.
  - `state: TicketState`, required. An unknown value raises `SEPendingMoveInvalidState`.
- Module `hscaffold.model.module.board.cache.pending.exception` re-exports the classes of `pending_move_exceptions.py`: `SEInvalidPendingMoveException(SEInvalidModelException)` first, then `SEPendingMoveInvalidRoadmapId` and `SEPendingMoveInvalidState`.

Module `hscaffold.model.module.board.cache.cache`:
- `class BoardCache(BaseModel)`:
  - `entries: List[CacheEntry] = []`. `None` gives []; a non-list raises `SEBoardCacheInvalidEntries`.
  - `pending: List[PendingMove] = []`. `None` gives []; a non-list raises `SEBoardCacheInvalidPending`.
  - `@model_validator(mode="after")`: two entries with one roadmap id raise `SEBoardCacheDuplicateEntry`, and two pending moves with one roadmap id raise `SEBoardCacheDuplicatePending`.
  - `def find(self, roadmap_id: str) -> Optional[CacheEntry]`
  - `def state_of(self, roadmap_id: str) -> Optional[TicketState]`: the column of the entry, or None when there is no entry.
  - `def is_closed(self, roadmap_id: str) -> bool`: False when there is no entry.
  - `def moved(self, roadmap_id: str, state: TicketState) -> BoardCache`: a new cache whose entry has `column=state`. The `closed` flag is kept, a missing entry is added, the pending move of that id is removed and the entries are sorted by `roadmap_id`.
  - `def closed_item(self, roadmap_id: str) -> BoardCache`: a new cache whose entry has `closed=True`. A missing entry is added with `column` None, and the entries are sorted.
  - `def queued(self, roadmap_id: str, state: TicketState) -> BoardCache`: a new cache whose earlier pending move of that id is replaced by `PendingMove(roadmap_id, state)`, put last. The entries are unchanged.
- Module `hscaffold.model.module.board.cache.exception` re-exports the classes of `board_cache_exceptions.py`: `SEInvalidBoardCacheException(SEInvalidModelException)` first, then `SEBoardCacheDuplicateEntry`, `SEBoardCacheDuplicatePending`, `SEBoardCacheInvalidEntries` and `SEBoardCacheInvalidPending`.

Every exception is built with `(cause: str, action: str)`. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.

Module `hscaffold.model.module.board.move.enums` holds two `@unique` `StrEnum`s, sorted by name:
- `BoardMoveOutcome`: `COLUMN_MISSING = "column-missing"`, `DEGRADED = "degraded"`, `MOVED = "moved"`, `NO_ITEM = "no-item"`, `NO_TOOL = "no-tool"`, `OFF = "off"`, `PENDING = "pending"`, `UNCHANGED = "unchanged"`.
- `TicketStep`: `MERGED = "merged"`, `PLAN_WRITTEN = "plan-written"`, `PULL_REQUEST_OPEN = "pull-request-open"`, `RUN_STARTED = "run-started"`.

### <a id="k04"></a>K04: Tests: the column mapping and the column of a parent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/board/column/test_column.py`
- `tests/module/board/column/stand_in_tool.py`
- `tests/module/board/column/parent/test_parent.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/board/column` collects the tests. The only collection errors allowed are the imports of `hscaffold.module.board.column` and `hscaffold.model.core.config.pm.column` (not written yet), which are reported. `uv run ruff check tests/module/board/column` passes.

**Brief:**

Write the tests of `module/board/column/`.

First, the mapping of the six ticket states to the tool's own columns, read from `project-management.columns`, with the six default names when there is none. REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md) and BR-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) apply. A mapped column the tool lacks means no move, with a message that names the state and the column (UC-F6-02 error flow 4c, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md).

Second, the column of an epic or a phase, worked out from its children: UC-F6-02 main flow step 6, E-F6-01 Lifecycle (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) and FL-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md). The rule: Done when every child is; Running while one child is planned, running or in review, or some are done; Ready when one can start; Backlog otherwise. A parent whose children only wait never shows as Running (acceptance criterion 6).

- `tests/module/board/column/test_column.py`, `TestBoardColumn`:
  - `mapping` on a `HarnessConfig` without `columns` gives Backlog, Ready, Planned, Running, In review and Done;
  - `mapping` with a written `columns` section uses its names, including two states mapped to one column;
  - `missing` returns the column name when the stand-in lists the state, and None otherwise;
  - an `SEProjectToolUnreachableError` of `check_columns` propagates.
  Build the `HarnessConfig` with `HarnessConfig.model_validate` from a dict that has `project`, `languages`, `git`, `project-management` and `ai-tools`, as `tests/module/board/board/creation/conftest.py` does in YAML.
- `tests/module/board/column/stand_in_tool.py`: one `StandInTool(ProjectToolAdapter)` helper, with `missing: List[TicketState]` returned by `check_columns` and `unreachable: bool` that makes `check_columns` raise `SEProjectToolUnreachableError`. The other operations are minimal. Copy the shape of `tests/module/board/claim/stand_in_tool.py`.
- `tests/module/board/column/parent/test_parent.py`, `TestParentColumn`, parametrised over the children's states:
  - no child gives Backlog;
  - all Done gives Done;
  - one Planned, one Running or one In review gives Running;
  - some Done with others in Backlog gives Running;
  - one Ready with the others in Backlog gives Ready;
  - only Backlog gives Backlog;
  - only Backlog and Ready never gives Running.

Rules: AGENT.md (Tests: no mocks, real stand-ins in their own file, one `Test<Subject>` class per file).

Interface (the tests and the code meet on it): Module `hscaffold.module.board.column.column`:
- `class BoardColumn`:
  - `def __init__(self, logger: Optional[Logger] = None) -> None`
  - `def mapping(self, config: HarnessConfig) -> ColumnMapping`:
    - `HarnessConfig` comes from `hscaffold.model.core.config.harness.config.config`, and `ColumnMapping` from `hscaffold.model.extension.adapter.pm.column.mapping.mapping`.
    - It reads `config.project_management.columns`, a `ProjectManagementColumnsConfig` of `hscaffold.model.core.config.pm.column.config` whose fields are `backlog`, `ready`, `planned`, `running`, `in_review` and `done`. When that is None it uses `ProjectManagementColumnsConfig()`, whose defaults are "Backlog", "Ready", "Planned", "Running", "In review" and "Done".
    - It returns `ColumnMapping(backlog=..., ready=..., planned=..., running=..., in_review=..., done=...)`.
  - `def missing(self, adapter: ProjectToolAdapter, mapping: ColumnMapping, state: TicketState) -> Optional[str]`:
    - `ProjectToolAdapter` comes from `hscaffold.extension.adapter.pm.tool`, and `TicketState` from `hscaffold.model.extension.adapter.pm.enums`.
    - It returns `mapping.column_for(state)` when `adapter.check_columns(mapping)` lists `state`, else None.
    - It lets the `SEProjectToolError` of the adapter (`hscaffold.model.extension.adapter.pm.exception`) propagate, its `Raises:` naming it.

Module `hscaffold.module.board.column.parent.parent`:
- `class ParentColumn`:
  - `def __init__(self, logger: Optional[Logger] = None) -> None`
  - `def state(self, children: Sequence[TicketState]) -> TicketState` applies these rules in order:
    1. no child gives `BACKLOG`;
    2. every child `DONE` gives `DONE`;
    3. one child `PLANNED`, `RUNNING` or `IN_REVIEW`, or at least one `DONE`, gives `RUNNING`;
    4. one child `READY` gives `READY`;
    5. anything else gives `BACKLOG`.
  - Children only in `BACKLOG` and `READY` never give `RUNNING`.

Both classes store `self.logger = logger if logger else getLogger(__name__)`, log at DEBUG what they decide and never print.

### <a id="k05"></a>K05: Tests: the moves of a card, its parents, its closing and the pending replay

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/board/move/stand_in_tool.py`
- `tests/module/board/move/conftest.py`
- `tests/module/board/move/replay/test_replay.py`
- `tests/module/board/move/parent/test_parent.py`
- `tests/module/board/move/closing/test_closing.py`
- `tests/module/board/move/move/test_order.py`
- `tests/module/board/move/move/test_tracking.py`
- `tests/module/board/move/move/test_unreachable.py`
- `tests/module/board/move/move/test_column.py`
- `tests/module/board/move/move/test_no_tool.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/board/move/replay tests/module/board/move/parent tests/module/board/move/closing tests/module/board/move/move` collects the tests. The only collection errors allowed are the imports of `hscaffold.module.board.move`, `hscaffold.module.board.column`, `hscaffold.model.module.board.cache` and `hscaffold.model.module.board.move` (not written yet), which are reported. `uv run ruff check tests/module/board/move` passes.

**Brief:**

Write the tests of the moves that the ticket commands make, against a stand-in tool per adapter. They follow UC-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), FL-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md), BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), BR-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md) and `move_item` of docs/technical/interfaces/pm-tool.md, which never clears an assignee.

Files:
- `stand_in_tool.py` and `conftest.py`, as the interface pins them. Read `tests/module/board/board/creation/conftest.py` and `tests/module/board/claim/stand_in_tool.py` for the shapes. The `root` fixture makes a real Git repository with `git` run as a child process, everything committed.
- `replay/test_replay.py`, `TestPendingReplay`:
  - a pending move is replayed and leaves the queue;
  - a pending move that fails again is kept, and nothing is printed (capsys);
  - the pending move of the skipped id is left alone;
  - a pending move of an id without an item is dropped.
- `parent/test_parent.py`, `TestParentMove` (acceptance criteria 5 and 6):
  - the epic moves to Running when its first ticket is Planned;
  - an epic whose tickets are in Backlog or Ready is never moved to Running;
  - the epic and then the phase move to Done when the last ticket is Done;
  - a parent move that fails is queued and printed once.
- `closing/test_closing.py`, `TestBoardClosing`:
  - the ticket is closed;
  - the epic is closed when all its tickets are, then the phase when all its epics are, then the milestone of the phase;
  - a refused close stops the closing, prints one line and leaves the item Done and open in the cache;
  - an item already closed is not closed again.
- `move/test_order.py`, `TestOrder` (acceptance criteria 1 and 7, parametrised over every adapter id):
  - `step` with PLAN_WRITTEN, RUN_STARTED, PULL_REQUEST_OPEN and MERGED moves the card through Planned, Running, In review and Done in that order (the `calls` of the stand-in);
  - the assignee of the claimed ticket is the same after every move;
  - a second `step` with the same step makes no call and returns UNCHANGED.
- `move/test_tracking.py`, `TestTracking` (acceptance criteria 2 and 9):
  - after the four moves, `git status --porcelain` prints nothing and `.hscaffold/board.json` has the same bytes as before;
  - the cache file in `.git/hscaffold/board-items.json` uses LF line ends only, and two runs on two fresh repositories give identical bytes.
- `move/test_unreachable.py`, `TestUnreachable` (acceptance criterion 3, UC-F6-02 error flows 4a and 4b):
  - with `unreachable` set, `move` returns PENDING without raising, prints exactly one line naming the ticket and the state, and keeps the move pending in the cache;
  - the next move, with the tool back, replays the pending move first;
  - with `unauthorized` set, the line names the adapter id and `hscaffold credentials set`.
- `move/test_column.py`, `TestColumn` (acceptance criterion 4): with `missing=[TicketState.RUNNING]` and a `harness.yaml` mapping `running: Doing`, `move("T1.01", RUNNING)` returns COLUMN_MISSING, makes no move call, queues nothing, and prints one line holding `running` and `Doing`.
- `move/test_no_tool.py`, `TestNoTool` (acceptance criterion 8): with `project-management.tool: none`, `step` returns NO_TOOL, prints nothing (capsys), writes no cache file and raises nothing. With `modules.board: false`, it returns OFF.

Rules: AGENT.md (Tests: real stand-ins, no `unittest.mock`, one `Test<Subject>` class per file; at most five Python files per folder, `conftest.py` aside). No test is async, as the moves are synchronous.

Interface (the tests and the code meet on it): Pinned for this task and for the code it tests.

Module `hscaffold.module.board.move.replay.replay`:
- `class PendingReplay`:
  - `def __init__(self, adapter: ProjectToolAdapter, logger: Optional[Logger] = None) -> None`
  - `def replay(self, cache: BoardCache, register: BoardRegister, skip: str) -> BoardCache` takes each move of `cache.pending` in order, except the one whose `roadmap_id == skip`:
    - when `register.find(id)` has a `tool_id`, it calls `adapter.move_item(tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved(id, state)`. An `SEProjectToolError` keeps the move pending, logs a WARNING and prints nothing.
    - a record that is missing or has no `tool_id` drops the move, with a WARNING.
    - It returns the new cache and never raises.

Module `hscaffold.module.board.move.parent.parent`:
- `class ParentMove`:
  - `LINE: ClassVar[str] = "The move of {item} to {state} is pending: {cause}"`
  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`
  - `def follow(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache`:
    - The epic is `register.find(record.parent)`. Its state is `ParentColumn().state(...)` over `cache.state_of(ticket) or TicketState.BACKLOG` for every ticket record whose `parent` is the epic, in register order.
    - Then the phase is `register.find(epic.parent)`. Its state comes from its epics: the computed state for this epic, and the cache state (or BACKLOG) for the others.
    - A parent whose computed state differs from `cache.state_of(parent)` is moved with `adapter.move_item(parent.tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved`. An `SEProjectToolError` gives `cache.queued(parent id, state)` and one WARNING line (`LINE`, `LineKind.WARNING`).
    - A parent that is missing or has no `tool_id` is skipped, with a DEBUG log.
    - It never raises.

Module `hscaffold.module.board.move.closing.closing`:
- `class BoardClosing`:
  - `LINE: ClassVar[str] = "{item} cannot be closed: {cause} It stays Done."`
  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`
  - `def close(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache` closes in this order:
    1. `adapter.close_item(record.tool_id)`, then `cache.closed_item(record.roadmap_id)`;
    2. the epic, once every ticket whose `parent` is the epic is closed in the cache (`close_item`, then `closed_item`);
    3. the phase, once every epic whose `parent` is the phase is closed;
    4. once the phase is closed, its `milestone`, with `adapter.close_milestone(milestone)`, when `PmCapability.MILESTONES` is in `adapter.CAPABILITIES`.
  - An item already closed in the cache is not closed again.
  - A `Degradation` or an `SEProjectToolError` stops the closing. It prints one WARNING line (`LINE`), and the item stays Done and open in the cache (UC-F6-02 7a). It never raises.

Module `hscaffold.module.board.move.move`:
- `class BoardMove(BoardFlow)`. `BoardFlow` comes from `hscaffold.module.board.flow` and gives `root`, `console` and `harness()`, which raises `SEBoardConfigRefused` and `SEBoardModuleOff`.
  - The line templates:
    - `NO_ITEM_LINE: ClassVar[str] = "No move of {ticket}: it has no item on the board. Create it with hscaffold board create."`
    - `COLUMN_LINE: ClassVar[str] = "No move of {ticket} to {state}: the column {column!r} is not on {adapter}. Check project-management.columns in harness.yaml."`
    - `PENDING_LINE: ClassVar[str] = "The move of {ticket} to {state} is pending: {cause} The next move replays it."`
    - `CREDENTIAL_LINE: ClassVar[str] = "The move of {ticket} to {state} is pending: {adapter} refused the credential. Set it with hscaffold credentials set."`
    - `DEGRADED_LINE: ClassVar[str] = "{operation}: {reason} Instead: {instead}"`
    - `CACHE_LINE: ClassVar[str] = "The board cache was not written: {cause}"`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, board_file: Optional[BoardFile] = None, cache_file: Optional[BoardCacheFile] = None, logger: Optional[Logger] = None) -> None`. `BoardFile` comes from `hscaffold.module.board.board.file.file`. Defaults: `BoardFile(root)`, `BoardCacheFile(root)`, and the adapter built at the first move.
  - `def state_of(self, step: TicketStep) -> TicketState`, with `match`: PLAN_WRITTEN gives PLANNED, RUN_STARTED gives RUNNING, PULL_REQUEST_OPEN gives IN_REVIEW and MERGED gives DONE.
  - `def step(self, ticket_id: str, step: TicketStep) -> BoardMoveOutcome` returns `self.move(ticket_id, self.state_of(step))`.
  - `def move(self, ticket_id: str, state: TicketState) -> BoardMoveOutcome` never raises. It goes through these steps:
    1. `self.harness()`: `SEBoardModuleOff` gives OFF, with nothing printed. `SEBoardConfigRefused` gives OFF and one WARNING line with its cause.
    2. `config.project_management.tool` is `ProjectManagementTool.NONE` (a `match`): it returns NO_TOOL, prints nothing and writes no file.
    3. `mapping = BoardColumn().mapping(config)`. When no adapter was given, `adapter = AdapterLookup().project_tool(config, mapping)` (`hscaffold.extension.adapter.lookup.lookup`).
    4. `register = board_file.read()`: an `SEBoardCreationFileInvalid` (`hscaffold.module.board.board.exception`), a missing record or a record without `tool_id` gives NO_ITEM and one WARNING line (`NO_ITEM_LINE`).
    5. `cache = cache_file.read()`, then `cache = PendingReplay(adapter).replay(cache, register, skip=ticket_id)`.
    6. When `cache.state_of(ticket_id) == state` and no move of the ticket is pending, it returns UNCHANGED: no call for the ticket, and the cache is written.
    7. When `BoardColumn().missing(adapter, mapping, state)` is not None, it returns COLUMN_MISSING with one WARNING line (`COLUMN_LINE`, naming `state.value` and the column). No move is made and nothing is queued.
    8. `adapter.move_item(record.tool_id, state)`:
       - a `BoardItem` gives MOVED and `cache.moved`;
       - a `Degradation` gives DEGRADED, one WARNING line (`DEGRADED_LINE`) and `cache.moved`;
       - an `SEProjectToolColumnError` gives COLUMN_MISSING (`COLUMN_LINE`);
       - an `SEProjectToolUnauthorizedError` gives PENDING, one line (`CREDENTIAL_LINE`) and `cache.queued`;
       - any other `SEProjectToolError` from `check_columns` or `move_item` (unreachable, refused, transition, rate-limited) gives PENDING, one line (`PENDING_LINE`, with `error.cause`) and `cache.queued`.
    9. After MOVED or DEGRADED, `cache = ParentMove(adapter, self.console).follow(cache, register, record)`. When `state` is DONE and `config.board` is None or `config.board.close_done` is true, `cache = BoardClosing(adapter, self.console).close(cache, register, record)`.
    10. `cache_file.write(cache)`: an `SEBoardMoveCacheUnwritable` gives one WARNING line (`CACHE_LINE`), and the outcome is kept.
  - It prints exactly one line for a failed move of the ticket. It reads the tracked board file and never writes it. It never calls `assign` or `unassign`, and logs no credential.

Used by these classes and built by other tasks of this plan:
- `BoardCache` (`hscaffold.model.module.board.cache.cache`): `entries`, `pending`, `find(roadmap_id) -> Optional[CacheEntry]`, `state_of(roadmap_id) -> Optional[TicketState]`, `is_closed(roadmap_id) -> bool`, `moved(roadmap_id, state) -> BoardCache`, `closed_item(roadmap_id) -> BoardCache` and `queued(roadmap_id, state) -> BoardCache`.
- `PendingMove(roadmap_id: str, state: TicketState)` (`hscaffold.model.module.board.cache.pending.pending`).
- `BoardMoveOutcome` and `TicketStep` (`hscaffold.model.module.board.move.enums`), with the values `column-missing`, `degraded`, `moved`, `no-item`, `no-tool`, `off`, `pending` and `unchanged`, and `merged`, `plan-written`, `pull-request-open` and `run-started`.
- `BoardColumn().mapping(config) -> ColumnMapping` and `BoardColumn().missing(adapter, mapping, state) -> Optional[str]` (`hscaffold.module.board.column.column`).
- `ParentColumn().state(children) -> TicketState` (`hscaffold.module.board.column.parent.parent`).
- `BoardCacheFile(root)` (`hscaffold.module.board.move.cache.cache`), with `path() -> Path` (`<git-dir>/hscaffold/board-items.json`), `read() -> BoardCache` (never raises) and `write(cache) -> None`, which raises `SEBoardMoveCacheUnwritable` (`hscaffold.module.board.move.exception`).
- From the prerequisites: `BoardRecord` and `BoardRegister` (T6.01, `find(roadmap_id)`), and `ProjectToolAdapter.move_item`, `check_columns`, `close_item`, `close_milestone` and `CAPABILITIES`.

Test helper `tests/module/board/move/stand_in_tool.py`:
- `class StandInTool(ProjectToolAdapter)`:
  - `ID: ClassVar[str] = "stand-in"`, `DISPLAY_NAME: ClassVar[str] = "Stand-in"`, `CAPABILITIES = frozenset({PmCapability.TRANSITIONS, PmCapability.MILESTONES, PmCapability.ASSIGNEES})`
  - `def __init__(self, mapping: Optional[ColumnMapping] = None) -> None`
  - Attributes:
    - `items: Dict[str, BoardItem]`, by tool id;
    - `calls: List[str]`, one entry per write: `"move <tool id> <state value>"`, `"close <tool id>"` or `"close-milestone <name>"`;
    - `unreachable: bool = False`: every operation raises `SEProjectToolUnreachableError(self.ID, operation, "The tool cannot be reached.", "Try again later.")`;
    - `unauthorized: bool = False`: `check_columns` and `move_item` raise `SEProjectToolUnauthorizedError`;
    - `missing: List[TicketState] = []`, returned by `check_columns`;
    - `refuse_close: bool = False`: `close_item` raises `SEProjectToolRefusedError`;
    - `degrade_moves: bool = False`: `move_item` returns a `Degradation`.
  - `move_item` keeps the item's `assignee` and returns the item with `column=state`. `close_item` sets `closed`. The other operations return minimal values.
  - A stand-in per adapter is `type("StandInOfAdapter", (StandInTool,), {"ID": adapter_id, "DISPLAY_NAME": adapter_id})()`.

Fixtures in `tests/module/board/move/conftest.py`:
- `ADAPTER_IDS = ["github-projects", "jira", "gitlab", "linear", "notion", "shortcut", "trello"]`
- `adapter_id`, parametrised over `ADAPTER_IDS`.
- `make_tool(adapter_id)`: a `StandInTool` holding the items `P1`, `E1.1`, `E1.2`, `T1.01` and `T1.02` (parent `E1.1`) and `T1.03` (parent `E1.2`), with tool ids `#1` to `#6`. `T1.01` is assigned to a `ToolAccount` (`hscaffold.model.extension.adapter.pm.tool.account.account`), and the phase has the milestone `P1`.
- `make_root(folder, tool, columns=None, board=True)`: a Git repository (`git init`, a local user name and email, one commit) holding `harness.yaml` (`project-management.tool` set to `tool`, an optional `columns` mapping, `modules.board` set to `board`) and `.hscaffold/board.json`, the `BoardRegister` of the same records written with `BoardFile`. Everything is committed, so `git status --porcelain` prints nothing.
- `root`, built from `tmp_path` and `adapter_id`; `tool`; and `console`, a `TerminalConsole()`.

### <a id="k06"></a>K06: Tests: the untracked cache file and the move errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/board/move/cache/test_cache.py`
- `tests/module/board/move/exception/test_board_move_errors.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/board/move/cache tests/module/board/move/exception` collects the tests. The only collection errors allowed are the imports of `hscaffold.module.board.move` and `hscaffold.model.module.board.cache` (not written yet), which are reported. `uv run ruff check` passes on both files.

**Brief:**

Write the tests of the file of the local, untracked board cache. BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) says the columns and the closed items live in a local cache outside the working tree. E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) gives the path `.git/hscaffold/board-items.json` (Proposed). UC-F6-02 error flow 5a (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) says a missing or damaged cache is rebuilt. The Platforms budget (docs/specs/05-non-functional/platforms.md) wants the same bytes on every system. Also write the tests of the errors of the move module.

- `tests/module/board/move/cache/test_cache.py`, `TestBoardCacheFile`, on `tmp_path`:
  - `path()` is `root/.git/hscaffold/board-items.json` when `.git` is a folder. When `.git` is a file whose line is `gitdir: <folder>`, it is `<folder>/hscaffold/board-items.json`, a relative folder being resolved against the root;
  - `read()` of a missing file gives an empty `BoardCache`;
  - `read()` of a file that is not JSON, or does not validate, gives an empty `BoardCache` without raising;
  - `write()` then `read()` round-trips a cache with entries and pending moves;
  - the bytes written are exactly the JSON of the cache with `indent=2` and sorted keys, kebab-case keys, a final LF and no CR;
  - `write()` into a path that cannot be created (a file where the `hscaffold` folder should be) raises `SEBoardMoveCacheUnwritable`, whose message names no content.
- `tests/module/board/move/exception/test_board_move_errors.py`, `TestBoardMoveErrors`:
  - `SEBoardMoveError` subclasses `SEBoardError`;
  - `SEBoardMoveCacheUnwritable` subclasses `SEBoardMoveError`;
  - the exit code of both is `ExitCode.FAILURE`;
  - both are importable from `hscaffold.module.board.move.exception`, whose `__all__` is sorted.
  Read `tests/module/board/exception/test_board_errors.py` for the style.

Rules: AGENT.md (Tests; Data and enums: `encoding="utf-8"`).

Interface (the tests and the code meet on it): Module `hscaffold.module.board.move.exception` re-exports, in a sorted `__all__`, the classes of `board_move_errors.py`:
- `SEBoardMoveError(SEBoardError)`. `SEBoardError` comes from `hscaffold.module.board.exception`, and the class inherits its `EXIT_CODE`, `ExitCode.FAILURE`.
- `SEBoardMoveCacheUnwritable(SEBoardMoveError)`.
Both are built with `(cause: str, action: str)`.

Module `hscaffold.module.board.move.cache.cache`:
- `class BoardCacheFile`:
  - `FOLDER: ClassVar[str] = "hscaffold"`
  - `NAME: ClassVar[str] = "board-items.json"`
  - `GIT_DIR_PREFIX: ClassVar[str] = "gitdir:"`
  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`
  - `def path(self) -> Path` returns `<git-dir>/hscaffold/board-items.json`. The Git folder is `root/.git` when that is a folder, else the folder its `gitdir:` line names, a relative one resolved against the root (as `ClaimFile` of `hscaffold.module.board.claim.file.file` finds it).
  - `def read(self) -> BoardCache` never raises:
    - a missing file gives `BoardCache()`;
    - a file that cannot be read (`OSError`), is not JSON (`ValueError`) or does not validate (`SEInvalidModelException` of `hscaffold.core.exception.base_exceptions`, or pydantic's `ValidationError`) logs a WARNING with the type of the error only, and gives `BoardCache()`: the cache is rebuilt.
  - `def write(self, cache: BoardCache) -> None` creates the folder and writes `json.dumps(cache.model_dump(mode="json", by_alias=True), indent=2, sort_keys=True) + "\n"`, in UTF-8 with LF line ends only (`newline="\n"`), so the bytes are the same on every system. An `OSError` is logged at ERROR, then raised as `SEBoardMoveCacheUnwritable`, whose cause names the path and never the content, chained `from error`.

Used from another task of this plan: `BoardCache` of `hscaffold.model.module.board.cache.cache`, with its fields `entries: List[CacheEntry]` and `pending: List[PendingMove]`, kebab-case keys (`roadmap-id`, `column`, `closed`, `state`).

### <a id="k07"></a>K07: Build the project-management.columns section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/pm/column/__init__.py`
- `src/hscaffold/model/core/config/pm/column/config.py`
- `src/hscaffold/model/core/config/pm/column/exception/__init__.py`
- `src/hscaffold/model/core/config/pm/column/exception/project_management_columns_config_exceptions.py`
- `src/hscaffold/model/core/config/pm/config.py`

**Done when:** `uv run pytest tests/model/core/config/pm tests/model/core/config/harness -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/core/config/pm` and `uv run mypy src` report nothing.

**Brief:**

Add the model of the `project-management.columns` section of `harness.yaml` to `src/hscaffold/model/core/config/pm/column/`, and the optional `columns` field to `ProjectManagementConfig`. The section maps each ticket state to the tool's own column, and the six default names apply when it is absent (REQ-T04-05, docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md). Two states may share one column (BR-F6-06, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md).

Follow AGENT.md: Pydantic models (D37), exceptions grouped in `<model>_exceptions.py` with the base first and re-exported in a sorted `__all__`, docstrings with `Attributes:` for every field and constant, no logging in `model/`, British English. Copy the shape of `src/hscaffold/model/core/config/pm/config.py` and its `exception/` package. `harness.yaml` without `columns` must load exactly as before, so `columns` defaults to None and is never written unless set. Pass the tests of K01 unchanged.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.pm.column.config`:
- `class ProjectManagementColumnsConfig(HarnessSection)`. `HarnessSection` comes from `hscaffold.model.core.config.harness_section`: kebab-case keys (D38), unknown keys refused, frozen, defaults validated.
  - `SECTION: ClassVar[str] = "project-management.columns"`
  - `backlog: str = Field(default="Backlog", description=...)`, key `backlog`
  - `ready: str = Field(default="Ready", ...)`, key `ready`
  - `planned: str = Field(default="Planned", ...)`, key `planned`
  - `running: str = Field(default="Running", ...)`, key `running`
  - `in_review: str = Field(default="In review", ...)`, key `in-review`
  - `done: str = Field(default="Done", ...)`, key `done`
  - Validators `validate_backlog`, `validate_ready`, `validate_planned`, `validate_running`, `validate_in_review` and `validate_done`, each `@field_validator(<field>, mode="before")` with the signature `(cls, value: JsonValue) -> JsonValue`:
    - `None` gives the field's default;
    - a string is stripped;
    - a non-string (a `bool` included) or an empty or blank string raises `SEProjectManagementColumnsConfigInvalid<Field>`. Its cause is `"Invalid project-management.columns.<key>: {value!r}."` and its action `"Must be a non-empty column name."`.
  - Two states may name the same column. An unknown key such as `review` raises `SEHarnessConfigUnknownKey`, from `hscaffold.model.core.config.harness.config.exception`, through `HarnessSection.validate_keys`.

Module `hscaffold.model.core.config.pm.column.exception` re-exports, in a sorted `__all__`, the classes of `project_management_columns_config_exceptions.py`:
- `SEInvalidProjectManagementColumnsConfigException(SEInvalidModelException)`, first. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.
- `SEProjectManagementColumnsConfigInvalidBacklog`, `SEProjectManagementColumnsConfigInvalidDone`, `SEProjectManagementColumnsConfigInvalidInReview`, `SEProjectManagementColumnsConfigInvalidPlanned`, `SEProjectManagementColumnsConfigInvalidReady` and `SEProjectManagementColumnsConfigInvalidRunning`. Each subclasses `SEInvalidProjectManagementColumnsConfigException` and is built with `(cause: str, action: str)`.

Changed: `hscaffold.model.core.config.pm.config.ProjectManagementConfig` gains `columns: Optional[ProjectManagementColumnsConfig] = Field(default=None, description="The column of each ticket state, absent unless written.")`, key `columns`. A mapping is validated as a `ProjectManagementColumnsConfig`. A section without `columns` loads as before, with `columns` None.

### <a id="k08"></a>K08: Build the board section and board.close-done

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K15](#k15), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/board/__init__.py`
- `src/hscaffold/model/core/config/board/config.py`
- `src/hscaffold/model/core/config/board/exception/__init__.py`
- `src/hscaffold/model/core/config/board/exception/board_config_exceptions.py`
- `src/hscaffold/model/core/config/harness/config/config.py`

**Done when:** `uv run pytest tests/model/core/config -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src` report nothing.

**Brief:**

Add the model of the `board` section of `harness.yaml` to `src/hscaffold/model/core/config/board/`, with its setting `close-done`, and the optional `board` field to `HarnessConfig`. UC-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md, Commands and configuration) says `board.close-done` is `true` by default and closes the items of what is done (Proposed, followed as written).

Follow AGENT.md: Pydantic models, a validator that refuses anything that is not a `bool`, grouped exceptions re-exported in a sorted `__all__`, docstrings, no logging in `model/`. Copy the shape of `src/hscaffold/model/core/config/pm/config.py`. In `HarnessConfig`, add the field beside the other optional sections (`rules`, `specs`, `gui`, `team`), absent unless written. Update its `Attributes:` and keep every existing validator unchanged. Pass the tests of K02.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.board.config`:
- `class BoardConfig(HarnessSection)`. `HarnessSection` comes from `hscaffold.model.core.config.harness_section`: kebab-case keys, unknown keys refused, frozen, defaults validated.
  - `SECTION: ClassVar[str] = "board"`
  - `close_done: bool = Field(default=True, description="Whether the items of what is done are closed.")`, key `close-done`
  - `validate_close_done`, a `@field_validator("close_done", mode="before")` with the signature `(cls, value: JsonValue) -> JsonValue`: `None` gives True and a `bool` is kept. Anything else (an int, a string, a list) raises `SEBoardConfigInvalidCloseDone`, with the cause `"Invalid board.close-done: {value!r}."` and the action `"Must be true or false."`.

Module `hscaffold.model.core.config.board.exception` re-exports, in a sorted `__all__`, the classes of `board_config_exceptions.py`:
- `SEInvalidBoardConfigException(SEInvalidModelException)`, first. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.
- `SEBoardConfigInvalidCloseDone(SEInvalidBoardConfigException)`, built with `(cause: str, action: str)`.

Changed: `hscaffold.model.core.config.harness.config.config.HarnessConfig` gains `board: Optional[BoardConfig] = Field(default=None, description="The board section, absent unless written.")`, key `board`. A `harness.yaml` without `board` loads as before.

Unknown keys raise `SEHarnessConfigUnknownKey`, from `hscaffold.model.core.config.harness.config.exception`.

### <a id="k09"></a>K09: Build the board cache models and the move enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K11](#k11), [K16](#k16), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/cache/__init__.py`
- `src/hscaffold/model/module/board/cache/cache.py`
- `src/hscaffold/model/module/board/cache/exception/__init__.py`
- `src/hscaffold/model/module/board/cache/exception/board_cache_exceptions.py`
- `src/hscaffold/model/module/board/cache/entry/__init__.py`
- `src/hscaffold/model/module/board/cache/entry/entry.py`
- `src/hscaffold/model/module/board/cache/entry/exception/__init__.py`
- `src/hscaffold/model/module/board/cache/entry/exception/cache_entry_exceptions.py`
- `src/hscaffold/model/module/board/cache/pending/__init__.py`
- `src/hscaffold/model/module/board/cache/pending/pending.py`
- `src/hscaffold/model/module/board/cache/pending/exception/__init__.py`
- `src/hscaffold/model/module/board/cache/pending/exception/pending_move_exceptions.py`
- `src/hscaffold/model/module/board/move/__init__.py`
- `src/hscaffold/model/module/board/move/enums.py`

**Done when:** `uv run pytest tests/model/module/board -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/module/board` and `uv run mypy src` report nothing.

**Brief:**

Add the models of the local, untracked board cache to `src/hscaffold/model/module/board/cache/`: each item's column and closed flag, and the pending moves. E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) says `column` and `closed` are "In the cache only", with the pending moves. BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) applies too. Also add the enums of the moves to `src/hscaffold/model/module/board/move/enums.py`. UC-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) gives the steps and the outcomes of a move.

Follow AGENT.md: Pydantic models (D37) with a `Field(description=...)` and a validator per field, each raising its own exception; `extra="forbid"` and `frozen=True`; enums `@unique`, sorted by name, with their members under `Attributes:`; no logging; models import only `hscaffold.model` and `hscaffold.core.exception`. Copy the shape of `src/hscaffold/model/module/board/record/record.py`, and of its `exception/` package. The methods return new models and never change the one they are called on. Pass the tests of K03.

Interface (the tests and the code meet on it): All three models share the config of `BoardRecord` (`hscaffold.model.module.board.record.record`): `extra="forbid"`, `frozen=True`, `validate_default=True`, `alias_generator=lambda name: name.replace("_", "-")`, with read by alias and by name, and kebab-case keys written.

Module `hscaffold.model.module.board.cache.entry.entry`:
- `class CacheEntry(BaseModel)`:
  - `roadmap_id: str`, key `roadmap-id`. It is stripped and must match `BoardRecord.ROADMAP_ID_PATTERN`; anything else raises `SECacheEntryInvalidRoadmapId`.
  - `column: Optional[TicketState] = None`. `TicketState` comes from `hscaffold.model.extension.adapter.pm.enums`. A string value is turned into a `TicketState`; an unknown value or a non-string raises `SECacheEntryInvalidColumn`.
  - `closed: bool = False`. `None` gives False; a non-bool raises `SECacheEntryInvalidClosed`.
- Module `hscaffold.model.module.board.cache.entry.exception` re-exports (sorted `__all__`) the classes of `cache_entry_exceptions.py`: `SEInvalidCacheEntryException(SEInvalidModelException)` first, then `SECacheEntryInvalidClosed`, `SECacheEntryInvalidColumn` and `SECacheEntryInvalidRoadmapId`.

Module `hscaffold.model.module.board.cache.pending.pending`:
- `class PendingMove(BaseModel)`:
  - `roadmap_id: str`, key `roadmap-id`, with the same rule; a bad one raises `SEPendingMoveInvalidRoadmapId`.
  - `state: TicketState`, required. An unknown value raises `SEPendingMoveInvalidState`.
- Module `hscaffold.model.module.board.cache.pending.exception` re-exports the classes of `pending_move_exceptions.py`: `SEInvalidPendingMoveException(SEInvalidModelException)` first, then `SEPendingMoveInvalidRoadmapId` and `SEPendingMoveInvalidState`.

Module `hscaffold.model.module.board.cache.cache`:
- `class BoardCache(BaseModel)`:
  - `entries: List[CacheEntry] = []`. `None` gives []; a non-list raises `SEBoardCacheInvalidEntries`.
  - `pending: List[PendingMove] = []`. `None` gives []; a non-list raises `SEBoardCacheInvalidPending`.
  - `@model_validator(mode="after")`: two entries with one roadmap id raise `SEBoardCacheDuplicateEntry`, and two pending moves with one roadmap id raise `SEBoardCacheDuplicatePending`.
  - `def find(self, roadmap_id: str) -> Optional[CacheEntry]`
  - `def state_of(self, roadmap_id: str) -> Optional[TicketState]`: the column of the entry, or None when there is no entry.
  - `def is_closed(self, roadmap_id: str) -> bool`: False when there is no entry.
  - `def moved(self, roadmap_id: str, state: TicketState) -> BoardCache`: a new cache whose entry has `column=state`. The `closed` flag is kept, a missing entry is added, the pending move of that id is removed and the entries are sorted by `roadmap_id`.
  - `def closed_item(self, roadmap_id: str) -> BoardCache`: a new cache whose entry has `closed=True`. A missing entry is added with `column` None, and the entries are sorted.
  - `def queued(self, roadmap_id: str, state: TicketState) -> BoardCache`: a new cache whose earlier pending move of that id is replaced by `PendingMove(roadmap_id, state)`, put last. The entries are unchanged.
- Module `hscaffold.model.module.board.cache.exception` re-exports the classes of `board_cache_exceptions.py`: `SEInvalidBoardCacheException(SEInvalidModelException)` first, then `SEBoardCacheDuplicateEntry`, `SEBoardCacheDuplicatePending`, `SEBoardCacheInvalidEntries` and `SEBoardCacheInvalidPending`.

Every exception is built with `(cause: str, action: str)`. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.

Module `hscaffold.model.module.board.move.enums` holds two `@unique` `StrEnum`s, sorted by name:
- `BoardMoveOutcome`: `COLUMN_MISSING = "column-missing"`, `DEGRADED = "degraded"`, `MOVED = "moved"`, `NO_ITEM = "no-item"`, `NO_TOOL = "no-tool"`, `OFF = "off"`, `PENDING = "pending"`, `UNCHANGED = "unchanged"`.
- `TicketStep`: `MERGED = "merged"`, `PLAN_WRITTEN = "plan-written"`, `PULL_REQUEST_OPEN = "pull-request-open"`, `RUN_STARTED = "run-started"`.

### <a id="k10"></a>K10: Build the column mapping and the column of a parent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K07](#k07) | [K12](#k12), [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/column/__init__.py`
- `src/hscaffold/module/board/column/column.py`
- `src/hscaffold/module/board/column/parent/__init__.py`
- `src/hscaffold/module/board/column/parent/parent.py`

**Done when:** `uv run pytest tests/module/board/column -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/board/column` and `uv run mypy src` report nothing.

**Brief:**

Build `src/hscaffold/module/board/column/`, which holds two pieces.

- `BoardColumn` turns `project-management.columns` into the `ColumnMapping` every adapter uses, with the six default names when the section is absent. REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md) and BR-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) apply. It also tells which mapped column the tool lacks, so that no move is made (UC-F6-02 error flow 4c, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md; `check_columns` of docs/technical/interfaces/pm-tool.md).
- `ParentColumn` works out the column of an epic or a phase from its children (UC-F6-02 main flow step 6, E-F6-01 Lifecycle in docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md, FL-F6-01 in docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md).

Follow AGENT.md and the layers of D54 (docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md): `module` uses `extension`, `core` and `model` only. Each class takes its logger last and stores it itself. Every function of several statements logs at DEBUG what it decided. Docstrings have `Args:`, `Returns:` and `Raises:`. Branch on enums with `match`/`case`. Hard-code no column name: the defaults come from `ProjectManagementColumnsConfig()`. Pass the tests of K04.

Interface (the tests and the code meet on it): Module `hscaffold.module.board.column.column`:
- `class BoardColumn`:
  - `def __init__(self, logger: Optional[Logger] = None) -> None`
  - `def mapping(self, config: HarnessConfig) -> ColumnMapping`:
    - `HarnessConfig` comes from `hscaffold.model.core.config.harness.config.config`, and `ColumnMapping` from `hscaffold.model.extension.adapter.pm.column.mapping.mapping`.
    - It reads `config.project_management.columns`, a `ProjectManagementColumnsConfig` of `hscaffold.model.core.config.pm.column.config` whose fields are `backlog`, `ready`, `planned`, `running`, `in_review` and `done`. When that is None it uses `ProjectManagementColumnsConfig()`, whose defaults are "Backlog", "Ready", "Planned", "Running", "In review" and "Done".
    - It returns `ColumnMapping(backlog=..., ready=..., planned=..., running=..., in_review=..., done=...)`.
  - `def missing(self, adapter: ProjectToolAdapter, mapping: ColumnMapping, state: TicketState) -> Optional[str]`:
    - `ProjectToolAdapter` comes from `hscaffold.extension.adapter.pm.tool`, and `TicketState` from `hscaffold.model.extension.adapter.pm.enums`.
    - It returns `mapping.column_for(state)` when `adapter.check_columns(mapping)` lists `state`, else None.
    - It lets the `SEProjectToolError` of the adapter (`hscaffold.model.extension.adapter.pm.exception`) propagate, its `Raises:` naming it.

Module `hscaffold.module.board.column.parent.parent`:
- `class ParentColumn`:
  - `def __init__(self, logger: Optional[Logger] = None) -> None`
  - `def state(self, children: Sequence[TicketState]) -> TicketState` applies these rules in order:
    1. no child gives `BACKLOG`;
    2. every child `DONE` gives `DONE`;
    3. one child `PLANNED`, `RUNNING` or `IN_REVIEW`, or at least one `DONE`, gives `RUNNING`;
    4. one child `READY` gives `READY`;
    5. anything else gives `BACKLOG`.
  - Children only in `BACKLOG` and `READY` never give `RUNNING`.

Both classes store `self.logger = logger if logger else getLogger(__name__)`, log at DEBUG what they decide and never print.

### <a id="k11"></a>K11: Build the untracked cache file and the move errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K09](#k09) | [K12](#k12), [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/move/__init__.py`
- `src/hscaffold/module/board/move/exception/__init__.py`
- `src/hscaffold/module/board/move/exception/board_move_errors.py`
- `src/hscaffold/module/board/move/cache/__init__.py`
- `src/hscaffold/module/board/move/cache/cache.py`

**Done when:** `uv run pytest tests/module/board/move/cache tests/module/board/move/exception -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/board/move` and `uv run mypy src` report nothing.

**Brief:**

Build the error family of the move module and `BoardCacheFile`, which reads and writes the untracked board cache in the Git folder. BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) and E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md, Proposed path `.git/hscaffold/board-items.json`) apply. A missing or damaged cache is rebuilt (UC-F6-02 error flow 5a, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md). The bytes are the same on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).

Follow AGENT.md:
- the error family shares `board_move_errors.py`, re-exported in a sorted `__all__`;
- open files with `encoding="utf-8"`;
- log at ERROR just before each `raise`, keeping the cause with `from error`;
- never log or quote the content of the cache, only its path and the error type.

Find the Git folder as `ClaimFile` of `src/hscaffold/module/board/claim/file/file.py` does, and read that file for the shape. Pass the tests of K06.

Interface (the tests and the code meet on it): Module `hscaffold.module.board.move.exception` re-exports, in a sorted `__all__`, the classes of `board_move_errors.py`:
- `SEBoardMoveError(SEBoardError)`. `SEBoardError` comes from `hscaffold.module.board.exception`, and the class inherits its `EXIT_CODE`, `ExitCode.FAILURE`.
- `SEBoardMoveCacheUnwritable(SEBoardMoveError)`.
Both are built with `(cause: str, action: str)`.

Module `hscaffold.module.board.move.cache.cache`:
- `class BoardCacheFile`:
  - `FOLDER: ClassVar[str] = "hscaffold"`
  - `NAME: ClassVar[str] = "board-items.json"`
  - `GIT_DIR_PREFIX: ClassVar[str] = "gitdir:"`
  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`
  - `def path(self) -> Path` returns `<git-dir>/hscaffold/board-items.json`. The Git folder is `root/.git` when that is a folder, else the folder its `gitdir:` line names, a relative one resolved against the root (as `ClaimFile` of `hscaffold.module.board.claim.file.file` finds it).
  - `def read(self) -> BoardCache` never raises:
    - a missing file gives `BoardCache()`;
    - a file that cannot be read (`OSError`), is not JSON (`ValueError`) or does not validate (`SEInvalidModelException` of `hscaffold.core.exception.base_exceptions`, or pydantic's `ValidationError`) logs a WARNING with the type of the error only, and gives `BoardCache()`: the cache is rebuilt.
  - `def write(self, cache: BoardCache) -> None` creates the folder and writes `json.dumps(cache.model_dump(mode="json", by_alias=True), indent=2, sort_keys=True) + "\n"`, in UTF-8 with LF line ends only (`newline="\n"`), so the bytes are the same on every system. An `OSError` is logged at ERROR, then raised as `SEBoardMoveCacheUnwritable`, whose cause names the path and never the content, chained `from error`.

Used from another task of this plan: `BoardCache` of `hscaffold.model.module.board.cache.cache`, with its fields `entries: List[CacheEntry]` and `pending: List[PendingMove]`, kebab-case keys (`roadmap-id`, `column`, `closed`, `state`).

### <a id="k15"></a>K15: Configuration docs: project-management.columns and board.close-done

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K07](#k07), [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`
- `docs/technical/configuration.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing, and `docs/technical/configuration.md` documents `project-management.columns` and `board.close-done` with their defaults.

**Brief:**

Document the two new optional sections of `harness.yaml`.

- `project-management.columns`: one tool column per state, under the keys `backlog`, `ready`, `planned`, `running`, `in-review` and `done`. Its defaults are Backlog, Ready, Planned, Running, In review and Done when it is absent. Two states may share one column, and an unknown state is refused. REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md) and BR-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) apply.
- `board.close-done`: `true` by default, closes the items of what is done (UC-F6-02, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md).

In `docs/technical/configuration.md`, add both to the Example and to the `project-management` section, and add a `board` section among the top-level keys, with the rule of each key and its default. Keep the page's existing order and shape.

In `src/hscaffold/model/core/config/README.md`, add `ProjectManagementColumnsConfig` (`pm/column/`) and `BoardConfig` (`board/`) to the prose, to the table of sections and to the Mermaid diagram, in the shape of the `readme` skill (`.claude/skills/readme/`).

Do not draw or touch `.graphify/` (TKT-29). Write British English with no em dash. The specification pages are read-only.

### <a id="k16"></a>K16: README of the board models: the cache and the move enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` prints nothing.

**Brief:**

Update `src/hscaffold/model/module/board/README.md` for the new folders.

- `cache/`: `BoardCache`, `CacheEntry` and `PendingMove`, the untracked cache of each item's column and closed flag and of the pending moves. The cache lives in `<git-dir>/hscaffold/board-items.json`, never in the working tree. E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) and BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) apply.
- `move/enums.py`: `BoardMoveOutcome` and `TicketStep` (UC-F6-02, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md).

Explain in prose how the tracked board file (`.hscaffold/board.json`, `BoardRegister`) and the untracked cache split the fields of a board item. Add the new models to the Mermaid diagram, in the shape of the `readme` skill (`.claude/skills/readme/`). Do not draw or touch `.graphify/` (TKT-29). Write British English with no em dash.

### <a id="k12"></a>K12: Build the pending replay, the parent moves and the closing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K09](#k09), [K10](#k10), [K11](#k11) | [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/move/replay/__init__.py`
- `src/hscaffold/module/board/move/replay/replay.py`
- `src/hscaffold/module/board/move/parent/__init__.py`
- `src/hscaffold/module/board/move/parent/parent.py`
- `src/hscaffold/module/board/move/closing/__init__.py`
- `src/hscaffold/module/board/move/closing/closing.py`

**Done when:** `uv run pytest tests/module/board/move/replay tests/module/board/move/parent tests/module/board/move/closing -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/board/move` and `uv run mypy src` report nothing.

**Brief:**

Build three parts of the move module.

- `PendingReplay` replays the moves the cache kept pending while the tool was down (UC-F6-02 error flows 4a and 4b, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md; FL-F6-01 Errors, docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md).
- `ParentMove` moves the epic and the phase when the column their children give changes (UC-F6-02 main flow step 6; E-F6-01 Lifecycle, docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md; BR-F6-06, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md).
- `BoardClosing`, on Done, closes the ticket's item, then each epic and phase whose items are all closed, then the milestone left with none open (UC-F6-02 main flow step 7 and error flow 7a; FL-F6-01 step 6; `close_item` and `close_milestone` of docs/technical/interfaces/pm-tool.md).

None of them raises, writes a tracked file or touches an assignee (BR-F6-02, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md). Only the console lines the interface pins are printed. Recompute the waiting tickets of BR-F6-07 nowhere: they belong to T6.14.

Follow AGENT.md: the logger is taken last and stored; WARNING for a failure the code recovers from; lazy log arguments; `match`/`case` on enums; catch `SEProjectToolError` (`hscaffold.model.extension.adapter.pm.exception`), never a bare `Exception`; no credential logged. `src/` never passes a logger when it builds a class (`ParentColumn()`). Pass the tests of K05 for these three classes: `tests/module/board/move/replay`, `parent` and `closing`.

Interface (the tests and the code meet on it): Pinned for this task and for the code it tests.

Module `hscaffold.module.board.move.replay.replay`:
- `class PendingReplay`:
  - `def __init__(self, adapter: ProjectToolAdapter, logger: Optional[Logger] = None) -> None`
  - `def replay(self, cache: BoardCache, register: BoardRegister, skip: str) -> BoardCache` takes each move of `cache.pending` in order, except the one whose `roadmap_id == skip`:
    - when `register.find(id)` has a `tool_id`, it calls `adapter.move_item(tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved(id, state)`. An `SEProjectToolError` keeps the move pending, logs a WARNING and prints nothing.
    - a record that is missing or has no `tool_id` drops the move, with a WARNING.
    - It returns the new cache and never raises.

Module `hscaffold.module.board.move.parent.parent`:
- `class ParentMove`:
  - `LINE: ClassVar[str] = "The move of {item} to {state} is pending: {cause}"`
  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`
  - `def follow(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache`:
    - The epic is `register.find(record.parent)`. Its state is `ParentColumn().state(...)` over `cache.state_of(ticket) or TicketState.BACKLOG` for every ticket record whose `parent` is the epic, in register order.
    - Then the phase is `register.find(epic.parent)`. Its state comes from its epics: the computed state for this epic, and the cache state (or BACKLOG) for the others.
    - A parent whose computed state differs from `cache.state_of(parent)` is moved with `adapter.move_item(parent.tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved`. An `SEProjectToolError` gives `cache.queued(parent id, state)` and one WARNING line (`LINE`, `LineKind.WARNING`).
    - A parent that is missing or has no `tool_id` is skipped, with a DEBUG log.
    - It never raises.

Module `hscaffold.module.board.move.closing.closing`:
- `class BoardClosing`:
  - `LINE: ClassVar[str] = "{item} cannot be closed: {cause} It stays Done."`
  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`
  - `def close(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache` closes in this order:
    1. `adapter.close_item(record.tool_id)`, then `cache.closed_item(record.roadmap_id)`;
    2. the epic, once every ticket whose `parent` is the epic is closed in the cache (`close_item`, then `closed_item`);
    3. the phase, once every epic whose `parent` is the phase is closed;
    4. once the phase is closed, its `milestone`, with `adapter.close_milestone(milestone)`, when `PmCapability.MILESTONES` is in `adapter.CAPABILITIES`.
  - An item already closed in the cache is not closed again.
  - A `Degradation` or an `SEProjectToolError` stops the closing. It prints one WARNING line (`LINE`), and the item stays Done and open in the cache (UC-F6-02 7a). It never raises.

Module `hscaffold.module.board.move.move`:
- `class BoardMove(BoardFlow)`. `BoardFlow` comes from `hscaffold.module.board.flow` and gives `root`, `console` and `harness()`, which raises `SEBoardConfigRefused` and `SEBoardModuleOff`.
  - The line templates:
    - `NO_ITEM_LINE: ClassVar[str] = "No move of {ticket}: it has no item on the board. Create it with hscaffold board create."`
    - `COLUMN_LINE: ClassVar[str] = "No move of {ticket} to {state}: the column {column!r} is not on {adapter}. Check project-management.columns in harness.yaml."`
    - `PENDING_LINE: ClassVar[str] = "The move of {ticket} to {state} is pending: {cause} The next move replays it."`
    - `CREDENTIAL_LINE: ClassVar[str] = "The move of {ticket} to {state} is pending: {adapter} refused the credential. Set it with hscaffold credentials set."`
    - `DEGRADED_LINE: ClassVar[str] = "{operation}: {reason} Instead: {instead}"`
    - `CACHE_LINE: ClassVar[str] = "The board cache was not written: {cause}"`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, board_file: Optional[BoardFile] = None, cache_file: Optional[BoardCacheFile] = None, logger: Optional[Logger] = None) -> None`. `BoardFile` comes from `hscaffold.module.board.board.file.file`. Defaults: `BoardFile(root)`, `BoardCacheFile(root)`, and the adapter built at the first move.
  - `def state_of(self, step: TicketStep) -> TicketState`, with `match`: PLAN_WRITTEN gives PLANNED, RUN_STARTED gives RUNNING, PULL_REQUEST_OPEN gives IN_REVIEW and MERGED gives DONE.
  - `def step(self, ticket_id: str, step: TicketStep) -> BoardMoveOutcome` returns `self.move(ticket_id, self.state_of(step))`.
  - `def move(self, ticket_id: str, state: TicketState) -> BoardMoveOutcome` never raises. It goes through these steps:
    1. `self.harness()`: `SEBoardModuleOff` gives OFF, with nothing printed. `SEBoardConfigRefused` gives OFF and one WARNING line with its cause.
    2. `config.project_management.tool` is `ProjectManagementTool.NONE` (a `match`): it returns NO_TOOL, prints nothing and writes no file.
    3. `mapping = BoardColumn().mapping(config)`. When no adapter was given, `adapter = AdapterLookup().project_tool(config, mapping)` (`hscaffold.extension.adapter.lookup.lookup`).
    4. `register = board_file.read()`: an `SEBoardCreationFileInvalid` (`hscaffold.module.board.board.exception`), a missing record or a record without `tool_id` gives NO_ITEM and one WARNING line (`NO_ITEM_LINE`).
    5. `cache = cache_file.read()`, then `cache = PendingReplay(adapter).replay(cache, register, skip=ticket_id)`.
    6. When `cache.state_of(ticket_id) == state` and no move of the ticket is pending, it returns UNCHANGED: no call for the ticket, and the cache is written.
    7. When `BoardColumn().missing(adapter, mapping, state)` is not None, it returns COLUMN_MISSING with one WARNING line (`COLUMN_LINE`, naming `state.value` and the column). No move is made and nothing is queued.
    8. `adapter.move_item(record.tool_id, state)`:
       - a `BoardItem` gives MOVED and `cache.moved`;
       - a `Degradation` gives DEGRADED, one WARNING line (`DEGRADED_LINE`) and `cache.moved`;
       - an `SEProjectToolColumnError` gives COLUMN_MISSING (`COLUMN_LINE`);
       - an `SEProjectToolUnauthorizedError` gives PENDING, one line (`CREDENTIAL_LINE`) and `cache.queued`;
       - any other `SEProjectToolError` from `check_columns` or `move_item` (unreachable, refused, transition, rate-limited) gives PENDING, one line (`PENDING_LINE`, with `error.cause`) and `cache.queued`.
    9. After MOVED or DEGRADED, `cache = ParentMove(adapter, self.console).follow(cache, register, record)`. When `state` is DONE and `config.board` is None or `config.board.close_done` is true, `cache = BoardClosing(adapter, self.console).close(cache, register, record)`.
    10. `cache_file.write(cache)`: an `SEBoardMoveCacheUnwritable` gives one WARNING line (`CACHE_LINE`), and the outcome is kept.
  - It prints exactly one line for a failed move of the ticket. It reads the tracked board file and never writes it. It never calls `assign` or `unassign`, and logs no credential.

Used by these classes and built by other tasks of this plan:
- `BoardCache` (`hscaffold.model.module.board.cache.cache`): `entries`, `pending`, `find(roadmap_id) -> Optional[CacheEntry]`, `state_of(roadmap_id) -> Optional[TicketState]`, `is_closed(roadmap_id) -> bool`, `moved(roadmap_id, state) -> BoardCache`, `closed_item(roadmap_id) -> BoardCache` and `queued(roadmap_id, state) -> BoardCache`.
- `PendingMove(roadmap_id: str, state: TicketState)` (`hscaffold.model.module.board.cache.pending.pending`).
- `BoardMoveOutcome` and `TicketStep` (`hscaffold.model.module.board.move.enums`), with the values `column-missing`, `degraded`, `moved`, `no-item`, `no-tool`, `off`, `pending` and `unchanged`, and `merged`, `plan-written`, `pull-request-open` and `run-started`.
- `BoardColumn().mapping(config) -> ColumnMapping` and `BoardColumn().missing(adapter, mapping, state) -> Optional[str]` (`hscaffold.module.board.column.column`).
- `ParentColumn().state(children) -> TicketState` (`hscaffold.module.board.column.parent.parent`).
- `BoardCacheFile(root)` (`hscaffold.module.board.move.cache.cache`), with `path() -> Path` (`<git-dir>/hscaffold/board-items.json`), `read() -> BoardCache` (never raises) and `write(cache) -> None`, which raises `SEBoardMoveCacheUnwritable` (`hscaffold.module.board.move.exception`).
- From the prerequisites: `BoardRecord` and `BoardRegister` (T6.01, `find(roadmap_id)`), and `ProjectToolAdapter.move_item`, `check_columns`, `close_item`, `close_milestone` and `CAPABILITIES`.

Test helper `tests/module/board/move/stand_in_tool.py`:
- `class StandInTool(ProjectToolAdapter)`:
  - `ID: ClassVar[str] = "stand-in"`, `DISPLAY_NAME: ClassVar[str] = "Stand-in"`, `CAPABILITIES = frozenset({PmCapability.TRANSITIONS, PmCapability.MILESTONES, PmCapability.ASSIGNEES})`
  - `def __init__(self, mapping: Optional[ColumnMapping] = None) -> None`
  - Attributes:
    - `items: Dict[str, BoardItem]`, by tool id;
    - `calls: List[str]`, one entry per write: `"move <tool id> <state value>"`, `"close <tool id>"` or `"close-milestone <name>"`;
    - `unreachable: bool = False`: every operation raises `SEProjectToolUnreachableError(self.ID, operation, "The tool cannot be reached.", "Try again later.")`;
    - `unauthorized: bool = False`: `check_columns` and `move_item` raise `SEProjectToolUnauthorizedError`;
    - `missing: List[TicketState] = []`, returned by `check_columns`;
    - `refuse_close: bool = False`: `close_item` raises `SEProjectToolRefusedError`;
    - `degrade_moves: bool = False`: `move_item` returns a `Degradation`.
  - `move_item` keeps the item's `assignee` and returns the item with `column=state`. `close_item` sets `closed`. The other operations return minimal values.
  - A stand-in per adapter is `type("StandInOfAdapter", (StandInTool,), {"ID": adapter_id, "DISPLAY_NAME": adapter_id})()`.

Fixtures in `tests/module/board/move/conftest.py`:
- `ADAPTER_IDS = ["github-projects", "jira", "gitlab", "linear", "notion", "shortcut", "trello"]`
- `adapter_id`, parametrised over `ADAPTER_IDS`.
- `make_tool(adapter_id)`: a `StandInTool` holding the items `P1`, `E1.1`, `E1.2`, `T1.01` and `T1.02` (parent `E1.1`) and `T1.03` (parent `E1.2`), with tool ids `#1` to `#6`. `T1.01` is assigned to a `ToolAccount` (`hscaffold.model.extension.adapter.pm.tool.account.account`), and the phase has the milestone `P1`.
- `make_root(folder, tool, columns=None, board=True)`: a Git repository (`git init`, a local user name and email, one commit) holding `harness.yaml` (`project-management.tool` set to `tool`, an optional `columns` mapping, `modules.board` set to `board`) and `.hscaffold/board.json`, the `BoardRegister` of the same records written with `BoardFile`. Everything is committed, so `git status --porcelain` prints nothing.
- `root`, built from `tmp_path` and `adapter_id`; `tool`; and `console`, a `TerminalConsole()`.

### <a id="k13"></a>K13: Build BoardMove, the one call each ticket command makes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K08](#k08), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/move/move.py`

**Done when:** `uv run pytest tests/module/board -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/board` and `uv run mypy src` report nothing.

**Brief:**

Build `BoardMove` in `src/hscaffold/module/board/move/move.py`. It names the ticket's new state from the step a ticket command reached and finds the tool's own column. The adapter's `move_item` moves the item, the local cache records the column, the epic and the phase follow, and on Done the items are closed. These come from UC-F6-02 main flow steps 1 to 7 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), FL-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md) and REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md).

The rules it keeps:
- A move never changes a tracked file (BR-F6-02, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md).
- The mapping is the same for every adapter (BR-F6-06, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md).
- A tool that is down, or a credential that expired, delays the move and never stops a run. The move is reported once and kept pending (error flows 4a and 4b).
- A missing column means no move, with a message naming the state and the column (4c).
- No tool means no move and no error (alternative flow A4).
- The assignee is kept (A3, `move_item` of docs/technical/interfaces/pm-tool.md).
- No credential is logged (docs/specs/05-non-functional/security.md).

Wiring `BoardMove.step` into the plan, run and finish commands is not part of this task: see the assumptions of the plan. Write the docstring's `Notes:` so that a ticket command needs only `BoardMove(root, console).step(ticket_id, TicketStep.<STEP>)`.

Follow AGENT.md: the class subclasses `BoardFlow`; the logger is taken last and stored; `match`/`case` on `TicketStep` and `ProjectManagementTool`; the specific `SEProjectToolError` subclasses (`hscaffold.model.extension.adapter.pm.exception`) are caught, never a bare `Exception`; one sentence per message line; lazy logging; the async methods after the sync ones (there are none). Pass the tests of K05 in `tests/module/board/move/move/`.

Interface (the tests and the code meet on it): Pinned for this task and for the code it tests.

Module `hscaffold.module.board.move.replay.replay`:
- `class PendingReplay`:
  - `def __init__(self, adapter: ProjectToolAdapter, logger: Optional[Logger] = None) -> None`
  - `def replay(self, cache: BoardCache, register: BoardRegister, skip: str) -> BoardCache` takes each move of `cache.pending` in order, except the one whose `roadmap_id == skip`:
    - when `register.find(id)` has a `tool_id`, it calls `adapter.move_item(tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved(id, state)`. An `SEProjectToolError` keeps the move pending, logs a WARNING and prints nothing.
    - a record that is missing or has no `tool_id` drops the move, with a WARNING.
    - It returns the new cache and never raises.

Module `hscaffold.module.board.move.parent.parent`:
- `class ParentMove`:
  - `LINE: ClassVar[str] = "The move of {item} to {state} is pending: {cause}"`
  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`
  - `def follow(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache`:
    - The epic is `register.find(record.parent)`. Its state is `ParentColumn().state(...)` over `cache.state_of(ticket) or TicketState.BACKLOG` for every ticket record whose `parent` is the epic, in register order.
    - Then the phase is `register.find(epic.parent)`. Its state comes from its epics: the computed state for this epic, and the cache state (or BACKLOG) for the others.
    - A parent whose computed state differs from `cache.state_of(parent)` is moved with `adapter.move_item(parent.tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved`. An `SEProjectToolError` gives `cache.queued(parent id, state)` and one WARNING line (`LINE`, `LineKind.WARNING`).
    - A parent that is missing or has no `tool_id` is skipped, with a DEBUG log.
    - It never raises.

Module `hscaffold.module.board.move.closing.closing`:
- `class BoardClosing`:
  - `LINE: ClassVar[str] = "{item} cannot be closed: {cause} It stays Done."`
  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`
  - `def close(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache` closes in this order:
    1. `adapter.close_item(record.tool_id)`, then `cache.closed_item(record.roadmap_id)`;
    2. the epic, once every ticket whose `parent` is the epic is closed in the cache (`close_item`, then `closed_item`);
    3. the phase, once every epic whose `parent` is the phase is closed;
    4. once the phase is closed, its `milestone`, with `adapter.close_milestone(milestone)`, when `PmCapability.MILESTONES` is in `adapter.CAPABILITIES`.
  - An item already closed in the cache is not closed again.
  - A `Degradation` or an `SEProjectToolError` stops the closing. It prints one WARNING line (`LINE`), and the item stays Done and open in the cache (UC-F6-02 7a). It never raises.

Module `hscaffold.module.board.move.move`:
- `class BoardMove(BoardFlow)`. `BoardFlow` comes from `hscaffold.module.board.flow` and gives `root`, `console` and `harness()`, which raises `SEBoardConfigRefused` and `SEBoardModuleOff`.
  - The line templates:
    - `NO_ITEM_LINE: ClassVar[str] = "No move of {ticket}: it has no item on the board. Create it with hscaffold board create."`
    - `COLUMN_LINE: ClassVar[str] = "No move of {ticket} to {state}: the column {column!r} is not on {adapter}. Check project-management.columns in harness.yaml."`
    - `PENDING_LINE: ClassVar[str] = "The move of {ticket} to {state} is pending: {cause} The next move replays it."`
    - `CREDENTIAL_LINE: ClassVar[str] = "The move of {ticket} to {state} is pending: {adapter} refused the credential. Set it with hscaffold credentials set."`
    - `DEGRADED_LINE: ClassVar[str] = "{operation}: {reason} Instead: {instead}"`
    - `CACHE_LINE: ClassVar[str] = "The board cache was not written: {cause}"`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, board_file: Optional[BoardFile] = None, cache_file: Optional[BoardCacheFile] = None, logger: Optional[Logger] = None) -> None`. `BoardFile` comes from `hscaffold.module.board.board.file.file`. Defaults: `BoardFile(root)`, `BoardCacheFile(root)`, and the adapter built at the first move.
  - `def state_of(self, step: TicketStep) -> TicketState`, with `match`: PLAN_WRITTEN gives PLANNED, RUN_STARTED gives RUNNING, PULL_REQUEST_OPEN gives IN_REVIEW and MERGED gives DONE.
  - `def step(self, ticket_id: str, step: TicketStep) -> BoardMoveOutcome` returns `self.move(ticket_id, self.state_of(step))`.
  - `def move(self, ticket_id: str, state: TicketState) -> BoardMoveOutcome` never raises. It goes through these steps:
    1. `self.harness()`: `SEBoardModuleOff` gives OFF, with nothing printed. `SEBoardConfigRefused` gives OFF and one WARNING line with its cause.
    2. `config.project_management.tool` is `ProjectManagementTool.NONE` (a `match`): it returns NO_TOOL, prints nothing and writes no file.
    3. `mapping = BoardColumn().mapping(config)`. When no adapter was given, `adapter = AdapterLookup().project_tool(config, mapping)` (`hscaffold.extension.adapter.lookup.lookup`).
    4. `register = board_file.read()`: an `SEBoardCreationFileInvalid` (`hscaffold.module.board.board.exception`), a missing record or a record without `tool_id` gives NO_ITEM and one WARNING line (`NO_ITEM_LINE`).
    5. `cache = cache_file.read()`, then `cache = PendingReplay(adapter).replay(cache, register, skip=ticket_id)`.
    6. When `cache.state_of(ticket_id) == state` and no move of the ticket is pending, it returns UNCHANGED: no call for the ticket, and the cache is written.
    7. When `BoardColumn().missing(adapter, mapping, state)` is not None, it returns COLUMN_MISSING with one WARNING line (`COLUMN_LINE`, naming `state.value` and the column). No move is made and nothing is queued.
    8. `adapter.move_item(record.tool_id, state)`:
       - a `BoardItem` gives MOVED and `cache.moved`;
       - a `Degradation` gives DEGRADED, one WARNING line (`DEGRADED_LINE`) and `cache.moved`;
       - an `SEProjectToolColumnError` gives COLUMN_MISSING (`COLUMN_LINE`);
       - an `SEProjectToolUnauthorizedError` gives PENDING, one line (`CREDENTIAL_LINE`) and `cache.queued`;
       - any other `SEProjectToolError` from `check_columns` or `move_item` (unreachable, refused, transition, rate-limited) gives PENDING, one line (`PENDING_LINE`, with `error.cause`) and `cache.queued`.
    9. After MOVED or DEGRADED, `cache = ParentMove(adapter, self.console).follow(cache, register, record)`. When `state` is DONE and `config.board` is None or `config.board.close_done` is true, `cache = BoardClosing(adapter, self.console).close(cache, register, record)`.
    10. `cache_file.write(cache)`: an `SEBoardMoveCacheUnwritable` gives one WARNING line (`CACHE_LINE`), and the outcome is kept.
  - It prints exactly one line for a failed move of the ticket. It reads the tracked board file and never writes it. It never calls `assign` or `unassign`, and logs no credential.

Used by these classes and built by other tasks of this plan:
- `BoardCache` (`hscaffold.model.module.board.cache.cache`): `entries`, `pending`, `find(roadmap_id) -> Optional[CacheEntry]`, `state_of(roadmap_id) -> Optional[TicketState]`, `is_closed(roadmap_id) -> bool`, `moved(roadmap_id, state) -> BoardCache`, `closed_item(roadmap_id) -> BoardCache` and `queued(roadmap_id, state) -> BoardCache`.
- `PendingMove(roadmap_id: str, state: TicketState)` (`hscaffold.model.module.board.cache.pending.pending`).
- `BoardMoveOutcome` and `TicketStep` (`hscaffold.model.module.board.move.enums`), with the values `column-missing`, `degraded`, `moved`, `no-item`, `no-tool`, `off`, `pending` and `unchanged`, and `merged`, `plan-written`, `pull-request-open` and `run-started`.
- `BoardColumn().mapping(config) -> ColumnMapping` and `BoardColumn().missing(adapter, mapping, state) -> Optional[str]` (`hscaffold.module.board.column.column`).
- `ParentColumn().state(children) -> TicketState` (`hscaffold.module.board.column.parent.parent`).
- `BoardCacheFile(root)` (`hscaffold.module.board.move.cache.cache`), with `path() -> Path` (`<git-dir>/hscaffold/board-items.json`), `read() -> BoardCache` (never raises) and `write(cache) -> None`, which raises `SEBoardMoveCacheUnwritable` (`hscaffold.module.board.move.exception`).
- From the prerequisites: `BoardRecord` and `BoardRegister` (T6.01, `find(roadmap_id)`), and `ProjectToolAdapter.move_item`, `check_columns`, `close_item`, `close_milestone` and `CAPABILITIES`.

Test helper `tests/module/board/move/stand_in_tool.py`:
- `class StandInTool(ProjectToolAdapter)`:
  - `ID: ClassVar[str] = "stand-in"`, `DISPLAY_NAME: ClassVar[str] = "Stand-in"`, `CAPABILITIES = frozenset({PmCapability.TRANSITIONS, PmCapability.MILESTONES, PmCapability.ASSIGNEES})`
  - `def __init__(self, mapping: Optional[ColumnMapping] = None) -> None`
  - Attributes:
    - `items: Dict[str, BoardItem]`, by tool id;
    - `calls: List[str]`, one entry per write: `"move <tool id> <state value>"`, `"close <tool id>"` or `"close-milestone <name>"`;
    - `unreachable: bool = False`: every operation raises `SEProjectToolUnreachableError(self.ID, operation, "The tool cannot be reached.", "Try again later.")`;
    - `unauthorized: bool = False`: `check_columns` and `move_item` raise `SEProjectToolUnauthorizedError`;
    - `missing: List[TicketState] = []`, returned by `check_columns`;
    - `refuse_close: bool = False`: `close_item` raises `SEProjectToolRefusedError`;
    - `degrade_moves: bool = False`: `move_item` returns a `Degradation`.
  - `move_item` keeps the item's `assignee` and returns the item with `column=state`. `close_item` sets `closed`. The other operations return minimal values.
  - A stand-in per adapter is `type("StandInOfAdapter", (StandInTool,), {"ID": adapter_id, "DISPLAY_NAME": adapter_id})()`.

Fixtures in `tests/module/board/move/conftest.py`:
- `ADAPTER_IDS = ["github-projects", "jira", "gitlab", "linear", "notion", "shortcut", "trello"]`
- `adapter_id`, parametrised over `ADAPTER_IDS`.
- `make_tool(adapter_id)`: a `StandInTool` holding the items `P1`, `E1.1`, `E1.2`, `T1.01` and `T1.02` (parent `E1.1`) and `T1.03` (parent `E1.2`), with tool ids `#1` to `#6`. `T1.01` is assigned to a `ToolAccount` (`hscaffold.model.extension.adapter.pm.tool.account.account`), and the phase has the milestone `P1`.
- `make_root(folder, tool, columns=None, board=True)`: a Git repository (`git init`, a local user name and email, one commit) holding `harness.yaml` (`project-management.tool` set to `tool`, an optional `columns` mapping, `modules.board` set to `board`) and `.hscaffold/board.json`, the `BoardRegister` of the same records written with `BoardFile`. Everything is committed, so `git status --porcelain` prints nothing.
- `root`, built from `tmp_path` and `adapter_id`; `tool`; and `console`, a `TerminalConsole()`.

### <a id="k14"></a>K14: README of the board module: columns and moves

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` prints nothing.

**Brief:**

Update `src/hscaffold/module/board/README.md` for the two new folders, `column/` and `move/`. Use the shape of the `readme` skill (`.claude/skills/readme/`) and keep the root README's header and the existing sections (TKT-29, REQ-T11-01).

Explain in prose how a card moves:
- the step of a ticket command is named as a state, and `project-management.columns` gives its column, with the six defaults;
- the adapter's `move_item` moves the item, and the untracked cache in the Git folder records the column, so no tracked file changes;
- the epic and the phase follow their children, with the rule that a parent whose children only wait never shows as Running;
- on Done, the items are closed, then the epics, phases and milestones;
- a tool that is down leaves the move pending, replayed by the next move, and never stops a run;
- no tool means no move.

Add the new classes (`BoardColumn`, `ParentColumn`, `BoardCacheFile`, `PendingReplay`, `ParentMove`, `BoardClosing` and `BoardMove`) to the existing Mermaid class diagram, and a Mermaid flowchart of one move. Say that `BoardMove.step(ticket_id, TicketStep)` is the one call each ticket command makes, and that wiring it into the plan, run and finish commands comes after T5.24 releases `src/hscaffold/module/ticket/README.md`.

Link UC-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), FL-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md), BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), BR-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) and REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md), as relative links from the README.

Do not draw or touch `.graphify/` (TKT-29). Write British English with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the project-management.columns section of harness.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/pm/column/test_config.py",
      "tests/model/core/config/pm/test_config.py"
    ],
    "brief": "Write the tests of the new `project-management.columns` section of `harness.yaml`, and of the new `columns` field of `ProjectManagementConfig`, before the code exists. They follow REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md): one entry per state, under the keys `backlog`, `ready`, `planned`, `running`, `in-review` and `done`. Each entry is a non-empty name. An unknown state is refused. With no mapping, the six default names are used. They also follow BR-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md): two states mapped to one column are allowed.\n\n- In `tests/model/core/config/pm/column/test_config.py`, write one `TestProjectManagementColumnsConfig` class with the six model tests of AGENT.md (Tests): `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Build the model with `model_validate` on kebab-case keys. Parametrise the bad values (an empty string, a blank string, a bool, an int, a list) per field, and assert the exact `SEProjectManagementColumnsConfigInvalid<Field>` exception. Also cover these cases:\n  - two states with the same column are accepted;\n  - the unknown key `review` raises `SEHarnessConfigUnknownKey`;\n  - `model_dump(by_alias=True)` writes `in-review`.\n- In the existing `tests/model/core/config/pm/test_config.py`, add tests to its existing class:\n  - a section without `columns` gives `columns` None;\n  - a `columns` mapping is validated into a `ProjectManagementColumnsConfig`;\n  - a bad entry inside it raises its field exception.\n  Keep every existing test unchanged.\n\nRules: AGENT.md (Tests, Pydantic models, Names D38). There is one `Test<Subject>` class per file and no `__init__.py`. Tests are named as sentences. Read `tests/model/core/config/pm/test_config.py` and `src/hscaffold/model/core/config/harness_section.py` first. The specification pages are read-only.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.pm.column.config`:\n- `class ProjectManagementColumnsConfig(HarnessSection)`. `HarnessSection` comes from `hscaffold.model.core.config.harness_section`: kebab-case keys (D38), unknown keys refused, frozen, defaults validated.\n  - `SECTION: ClassVar[str] = \"project-management.columns\"`\n  - `backlog: str = Field(default=\"Backlog\", description=...)`, key `backlog`\n  - `ready: str = Field(default=\"Ready\", ...)`, key `ready`\n  - `planned: str = Field(default=\"Planned\", ...)`, key `planned`\n  - `running: str = Field(default=\"Running\", ...)`, key `running`\n  - `in_review: str = Field(default=\"In review\", ...)`, key `in-review`\n  - `done: str = Field(default=\"Done\", ...)`, key `done`\n  - Validators `validate_backlog`, `validate_ready`, `validate_planned`, `validate_running`, `validate_in_review` and `validate_done`, each `@field_validator(<field>, mode=\"before\")` with the signature `(cls, value: JsonValue) -> JsonValue`:\n    - `None` gives the field's default;\n    - a string is stripped;\n    - a non-string (a `bool` included) or an empty or blank string raises `SEProjectManagementColumnsConfigInvalid<Field>`. Its cause is `\"Invalid project-management.columns.<key>: {value!r}.\"` and its action `\"Must be a non-empty column name.\"`.\n  - Two states may name the same column. An unknown key such as `review` raises `SEHarnessConfigUnknownKey`, from `hscaffold.model.core.config.harness.config.exception`, through `HarnessSection.validate_keys`.\n\nModule `hscaffold.model.core.config.pm.column.exception` re-exports, in a sorted `__all__`, the classes of `project_management_columns_config_exceptions.py`:\n- `SEInvalidProjectManagementColumnsConfigException(SEInvalidModelException)`, first. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.\n- `SEProjectManagementColumnsConfigInvalidBacklog`, `SEProjectManagementColumnsConfigInvalidDone`, `SEProjectManagementColumnsConfigInvalidInReview`, `SEProjectManagementColumnsConfigInvalidPlanned`, `SEProjectManagementColumnsConfigInvalidReady` and `SEProjectManagementColumnsConfigInvalidRunning`. Each subclasses `SEInvalidProjectManagementColumnsConfigException` and is built with `(cause: str, action: str)`.\n\nChanged: `hscaffold.model.core.config.pm.config.ProjectManagementConfig` gains `columns: Optional[ProjectManagementColumnsConfig] = Field(default=None, description=\"The column of each ticket state, absent unless written.\")`, key `columns`. A mapping is validated as a `ProjectManagementColumnsConfig`. A section without `columns` loads as before, with `columns` None.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/core/config/pm/column/test_config.py tests/model/core/config/pm/test_config.py` collects the tests. The only collection error allowed is the import of `hscaffold.model.core.config.pm.column` (not written yet), which is reported. `uv run ruff check` passes on both files.",
    "interface": "Module `hscaffold.model.core.config.pm.column.config`:\n- `class ProjectManagementColumnsConfig(HarnessSection)`. `HarnessSection` comes from `hscaffold.model.core.config.harness_section`: kebab-case keys (D38), unknown keys refused, frozen, defaults validated.\n  - `SECTION: ClassVar[str] = \"project-management.columns\"`\n  - `backlog: str = Field(default=\"Backlog\", description=...)`, key `backlog`\n  - `ready: str = Field(default=\"Ready\", ...)`, key `ready`\n  - `planned: str = Field(default=\"Planned\", ...)`, key `planned`\n  - `running: str = Field(default=\"Running\", ...)`, key `running`\n  - `in_review: str = Field(default=\"In review\", ...)`, key `in-review`\n  - `done: str = Field(default=\"Done\", ...)`, key `done`\n  - Validators `validate_backlog`, `validate_ready`, `validate_planned`, `validate_running`, `validate_in_review` and `validate_done`, each `@field_validator(<field>, mode=\"before\")` with the signature `(cls, value: JsonValue) -> JsonValue`:\n    - `None` gives the field's default;\n    - a string is stripped;\n    - a non-string (a `bool` included) or an empty or blank string raises `SEProjectManagementColumnsConfigInvalid<Field>`. Its cause is `\"Invalid project-management.columns.<key>: {value!r}.\"` and its action `\"Must be a non-empty column name.\"`.\n  - Two states may name the same column. An unknown key such as `review` raises `SEHarnessConfigUnknownKey`, from `hscaffold.model.core.config.harness.config.exception`, through `HarnessSection.validate_keys`.\n\nModule `hscaffold.model.core.config.pm.column.exception` re-exports, in a sorted `__all__`, the classes of `project_management_columns_config_exceptions.py`:\n- `SEInvalidProjectManagementColumnsConfigException(SEInvalidModelException)`, first. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.\n- `SEProjectManagementColumnsConfigInvalidBacklog`, `SEProjectManagementColumnsConfigInvalidDone`, `SEProjectManagementColumnsConfigInvalidInReview`, `SEProjectManagementColumnsConfigInvalidPlanned`, `SEProjectManagementColumnsConfigInvalidReady` and `SEProjectManagementColumnsConfigInvalidRunning`. Each subclasses `SEInvalidProjectManagementColumnsConfigException` and is built with `(cause: str, action: str)`.\n\nChanged: `hscaffold.model.core.config.pm.config.ProjectManagementConfig` gains `columns: Optional[ProjectManagementColumnsConfig] = Field(default=None, description=\"The column of each ticket state, absent unless written.\")`, key `columns`. A mapping is validated as a `ProjectManagementColumnsConfig`. A section without `columns` loads as before, with `columns` None.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the board section of harness.yaml and its close-done setting",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/board/test_config.py",
      "tests/model/core/config/harness/config/test_config.py"
    ],
    "brief": "Write the tests of the new `board` section of `harness.yaml`, with its setting `close-done` (UC-F6-02, Commands and configuration: `board.close-done`, `true` by default, closes the items of what is done; docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md). Also write the tests of the new `board` field of `HarnessConfig`.\n\n- In `tests/model/core/config/board/test_config.py`, write one `TestBoardConfig` class with the six model tests of AGENT.md: `test_defaults` (`close_done` is True), `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (an int, `\"yes\"`, a list, each raising `SEBoardConfigInvalidCloseDone`), `test_rejects_unknown_keys` (raising `SEHarnessConfigUnknownKey`) and `test_round_trip` (the key `close-done` is written).\n- In the existing `tests/model/core/config/harness/config/test_config.py`, add tests to its existing class:\n  - a `harness.yaml` mapping without `board` gives `board` None;\n  - `board: {close-done: false}` gives a `BoardConfig` with `close_done` False;\n  - a bad `close-done` raises `SEBoardConfigInvalidCloseDone`.\n  Keep every existing test unchanged.\n\nRules: AGENT.md (Tests, Pydantic models: reject anything that is not a `bool`). Read the existing `tests/model/core/config/harness/config/test_config.py` and `src/hscaffold/model/core/config/harness_section.py` first.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.board.config`:\n- `class BoardConfig(HarnessSection)`. `HarnessSection` comes from `hscaffold.model.core.config.harness_section`: kebab-case keys, unknown keys refused, frozen, defaults validated.\n  - `SECTION: ClassVar[str] = \"board\"`\n  - `close_done: bool = Field(default=True, description=\"Whether the items of what is done are closed.\")`, key `close-done`\n  - `validate_close_done`, a `@field_validator(\"close_done\", mode=\"before\")` with the signature `(cls, value: JsonValue) -> JsonValue`: `None` gives True and a `bool` is kept. Anything else (an int, a string, a list) raises `SEBoardConfigInvalidCloseDone`, with the cause `\"Invalid board.close-done: {value!r}.\"` and the action `\"Must be true or false.\"`.\n\nModule `hscaffold.model.core.config.board.exception` re-exports, in a sorted `__all__`, the classes of `board_config_exceptions.py`:\n- `SEInvalidBoardConfigException(SEInvalidModelException)`, first. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.\n- `SEBoardConfigInvalidCloseDone(SEInvalidBoardConfigException)`, built with `(cause: str, action: str)`.\n\nChanged: `hscaffold.model.core.config.harness.config.config.HarnessConfig` gains `board: Optional[BoardConfig] = Field(default=None, description=\"The board section, absent unless written.\")`, key `board`. A `harness.yaml` without `board` loads as before.\n\nUnknown keys raise `SEHarnessConfigUnknownKey`, from `hscaffold.model.core.config.harness.config.exception`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/core/config/board/test_config.py tests/model/core/config/harness/config/test_config.py` collects the tests. The only collection error allowed is the import of `hscaffold.model.core.config.board` (not written yet), which is reported. `uv run ruff check` passes on both files.",
    "interface": "Module `hscaffold.model.core.config.board.config`:\n- `class BoardConfig(HarnessSection)`. `HarnessSection` comes from `hscaffold.model.core.config.harness_section`: kebab-case keys, unknown keys refused, frozen, defaults validated.\n  - `SECTION: ClassVar[str] = \"board\"`\n  - `close_done: bool = Field(default=True, description=\"Whether the items of what is done are closed.\")`, key `close-done`\n  - `validate_close_done`, a `@field_validator(\"close_done\", mode=\"before\")` with the signature `(cls, value: JsonValue) -> JsonValue`: `None` gives True and a `bool` is kept. Anything else (an int, a string, a list) raises `SEBoardConfigInvalidCloseDone`, with the cause `\"Invalid board.close-done: {value!r}.\"` and the action `\"Must be true or false.\"`.\n\nModule `hscaffold.model.core.config.board.exception` re-exports, in a sorted `__all__`, the classes of `board_config_exceptions.py`:\n- `SEInvalidBoardConfigException(SEInvalidModelException)`, first. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.\n- `SEBoardConfigInvalidCloseDone(SEInvalidBoardConfigException)`, built with `(cause: str, action: str)`.\n\nChanged: `hscaffold.model.core.config.harness.config.config.HarnessConfig` gains `board: Optional[BoardConfig] = Field(default=None, description=\"The board section, absent unless written.\")`, key `board`. A `harness.yaml` without `board` loads as before.\n\nUnknown keys raise `SEHarnessConfigUnknownKey`, from `hscaffold.model.core.config.harness.config.exception`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the board cache models and the move enums",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/board/cache/test_cache.py",
      "tests/model/module/board/cache/entry/test_entry.py",
      "tests/model/module/board/cache/pending/test_pending.py",
      "tests/model/module/board/move/test_enums.py"
    ],
    "brief": "Write the tests of the models of the local, untracked board cache. E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) says `column` and `closed` are \"In the cache only\", and the cache holds the pending moves. BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) applies too. Also write the tests of the two enums of the moves. UC-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) names the steps: the plan is written, the run starts, the pull request is open, the pull request is merged.\n\n- `tests/model/module/board/cache/entry/test_entry.py`: `TestCacheEntry`, with the six model tests. Bad roadmap ids (empty, `X1`, an int) raise `SECacheEntryInvalidRoadmapId`. An unknown column raises `SECacheEntryInvalidColumn`. A non-bool `closed` raises `SECacheEntryInvalidClosed`. The round trip writes `roadmap-id`.\n- `tests/model/module/board/cache/pending/test_pending.py`: `TestPendingMove`, with the six model tests. The `state` is required and an unknown one raises `SEPendingMoveInvalidState`.\n- `tests/model/module/board/cache/test_cache.py`: `TestBoardCache`, with the six model tests, plus these cases:\n  - duplicate entries raise `SEBoardCacheDuplicateEntry`, and duplicate pending moves raise `SEBoardCacheDuplicatePending`;\n  - `find`, `state_of` and `is_closed` on present and missing ids;\n  - `moved` sets the column, keeps `closed`, adds a missing entry, removes the pending move of that id and keeps the entries sorted by roadmap id;\n  - `closed_item` sets `closed`;\n  - `queued` replaces an earlier pending move of the same id and puts it last;\n  - every method returns a new cache and leaves the old one unchanged.\n- `tests/model/module/board/move/test_enums.py`: one `TestEnums` class. It checks the exact values of `BoardMoveOutcome` and `TicketStep`, and that the values hold no underscore.\n\nRules: AGENT.md (Tests: the six tests of every model; Data and enums). Read `tests/model/module/board/record/test_record.py` for the style.\n\nInterface (the tests and the code meet on it): All three models share the config of `BoardRecord` (`hscaffold.model.module.board.record.record`): `extra=\"forbid\"`, `frozen=True`, `validate_default=True`, `alias_generator=lambda name: name.replace(\"_\", \"-\")`, with read by alias and by name, and kebab-case keys written.\n\nModule `hscaffold.model.module.board.cache.entry.entry`:\n- `class CacheEntry(BaseModel)`:\n  - `roadmap_id: str`, key `roadmap-id`. It is stripped and must match `BoardRecord.ROADMAP_ID_PATTERN`; anything else raises `SECacheEntryInvalidRoadmapId`.\n  - `column: Optional[TicketState] = None`. `TicketState` comes from `hscaffold.model.extension.adapter.pm.enums`. A string value is turned into a `TicketState`; an unknown value or a non-string raises `SECacheEntryInvalidColumn`.\n  - `closed: bool = False`. `None` gives False; a non-bool raises `SECacheEntryInvalidClosed`.\n- Module `hscaffold.model.module.board.cache.entry.exception` re-exports (sorted `__all__`) the classes of `cache_entry_exceptions.py`: `SEInvalidCacheEntryException(SEInvalidModelException)` first, then `SECacheEntryInvalidClosed`, `SECacheEntryInvalidColumn` and `SECacheEntryInvalidRoadmapId`.\n\nModule `hscaffold.model.module.board.cache.pending.pending`:\n- `class PendingMove(BaseModel)`:\n  - `roadmap_id: str`, key `roadmap-id`, with the same rule; a bad one raises `SEPendingMoveInvalidRoadmapId`.\n  - `state: TicketState`, required. An unknown value raises `SEPendingMoveInvalidState`.\n- Module `hscaffold.model.module.board.cache.pending.exception` re-exports the classes of `pending_move_exceptions.py`: `SEInvalidPendingMoveException(SEInvalidModelException)` first, then `SEPendingMoveInvalidRoadmapId` and `SEPendingMoveInvalidState`.\n\nModule `hscaffold.model.module.board.cache.cache`:\n- `class BoardCache(BaseModel)`:\n  - `entries: List[CacheEntry] = []`. `None` gives []; a non-list raises `SEBoardCacheInvalidEntries`.\n  - `pending: List[PendingMove] = []`. `None` gives []; a non-list raises `SEBoardCacheInvalidPending`.\n  - `@model_validator(mode=\"after\")`: two entries with one roadmap id raise `SEBoardCacheDuplicateEntry`, and two pending moves with one roadmap id raise `SEBoardCacheDuplicatePending`.\n  - `def find(self, roadmap_id: str) -> Optional[CacheEntry]`\n  - `def state_of(self, roadmap_id: str) -> Optional[TicketState]`: the column of the entry, or None when there is no entry.\n  - `def is_closed(self, roadmap_id: str) -> bool`: False when there is no entry.\n  - `def moved(self, roadmap_id: str, state: TicketState) -> BoardCache`: a new cache whose entry has `column=state`. The `closed` flag is kept, a missing entry is added, the pending move of that id is removed and the entries are sorted by `roadmap_id`.\n  - `def closed_item(self, roadmap_id: str) -> BoardCache`: a new cache whose entry has `closed=True`. A missing entry is added with `column` None, and the entries are sorted.\n  - `def queued(self, roadmap_id: str, state: TicketState) -> BoardCache`: a new cache whose earlier pending move of that id is replaced by `PendingMove(roadmap_id, state)`, put last. The entries are unchanged.\n- Module `hscaffold.model.module.board.cache.exception` re-exports the classes of `board_cache_exceptions.py`: `SEInvalidBoardCacheException(SEInvalidModelException)` first, then `SEBoardCacheDuplicateEntry`, `SEBoardCacheDuplicatePending`, `SEBoardCacheInvalidEntries` and `SEBoardCacheInvalidPending`.\n\nEvery exception is built with `(cause: str, action: str)`. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.\n\nModule `hscaffold.model.module.board.move.enums` holds two `@unique` `StrEnum`s, sorted by name:\n- `BoardMoveOutcome`: `COLUMN_MISSING = \"column-missing\"`, `DEGRADED = \"degraded\"`, `MOVED = \"moved\"`, `NO_ITEM = \"no-item\"`, `NO_TOOL = \"no-tool\"`, `OFF = \"off\"`, `PENDING = \"pending\"`, `UNCHANGED = \"unchanged\"`.\n- `TicketStep`: `MERGED = \"merged\"`, `PLAN_WRITTEN = \"plan-written\"`, `PULL_REQUEST_OPEN = \"pull-request-open\"`, `RUN_STARTED = \"run-started\"`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/module/board/cache tests/model/module/board/move` collects the tests. The only collection errors allowed are the imports of `hscaffold.model.module.board.cache` and `hscaffold.model.module.board.move` (not written yet), which are reported. `uv run ruff check` passes on the four files.",
    "interface": "All three models share the config of `BoardRecord` (`hscaffold.model.module.board.record.record`): `extra=\"forbid\"`, `frozen=True`, `validate_default=True`, `alias_generator=lambda name: name.replace(\"_\", \"-\")`, with read by alias and by name, and kebab-case keys written.\n\nModule `hscaffold.model.module.board.cache.entry.entry`:\n- `class CacheEntry(BaseModel)`:\n  - `roadmap_id: str`, key `roadmap-id`. It is stripped and must match `BoardRecord.ROADMAP_ID_PATTERN`; anything else raises `SECacheEntryInvalidRoadmapId`.\n  - `column: Optional[TicketState] = None`. `TicketState` comes from `hscaffold.model.extension.adapter.pm.enums`. A string value is turned into a `TicketState`; an unknown value or a non-string raises `SECacheEntryInvalidColumn`.\n  - `closed: bool = False`. `None` gives False; a non-bool raises `SECacheEntryInvalidClosed`.\n- Module `hscaffold.model.module.board.cache.entry.exception` re-exports (sorted `__all__`) the classes of `cache_entry_exceptions.py`: `SEInvalidCacheEntryException(SEInvalidModelException)` first, then `SECacheEntryInvalidClosed`, `SECacheEntryInvalidColumn` and `SECacheEntryInvalidRoadmapId`.\n\nModule `hscaffold.model.module.board.cache.pending.pending`:\n- `class PendingMove(BaseModel)`:\n  - `roadmap_id: str`, key `roadmap-id`, with the same rule; a bad one raises `SEPendingMoveInvalidRoadmapId`.\n  - `state: TicketState`, required. An unknown value raises `SEPendingMoveInvalidState`.\n- Module `hscaffold.model.module.board.cache.pending.exception` re-exports the classes of `pending_move_exceptions.py`: `SEInvalidPendingMoveException(SEInvalidModelException)` first, then `SEPendingMoveInvalidRoadmapId` and `SEPendingMoveInvalidState`.\n\nModule `hscaffold.model.module.board.cache.cache`:\n- `class BoardCache(BaseModel)`:\n  - `entries: List[CacheEntry] = []`. `None` gives []; a non-list raises `SEBoardCacheInvalidEntries`.\n  - `pending: List[PendingMove] = []`. `None` gives []; a non-list raises `SEBoardCacheInvalidPending`.\n  - `@model_validator(mode=\"after\")`: two entries with one roadmap id raise `SEBoardCacheDuplicateEntry`, and two pending moves with one roadmap id raise `SEBoardCacheDuplicatePending`.\n  - `def find(self, roadmap_id: str) -> Optional[CacheEntry]`\n  - `def state_of(self, roadmap_id: str) -> Optional[TicketState]`: the column of the entry, or None when there is no entry.\n  - `def is_closed(self, roadmap_id: str) -> bool`: False when there is no entry.\n  - `def moved(self, roadmap_id: str, state: TicketState) -> BoardCache`: a new cache whose entry has `column=state`. The `closed` flag is kept, a missing entry is added, the pending move of that id is removed and the entries are sorted by `roadmap_id`.\n  - `def closed_item(self, roadmap_id: str) -> BoardCache`: a new cache whose entry has `closed=True`. A missing entry is added with `column` None, and the entries are sorted.\n  - `def queued(self, roadmap_id: str, state: TicketState) -> BoardCache`: a new cache whose earlier pending move of that id is replaced by `PendingMove(roadmap_id, state)`, put last. The entries are unchanged.\n- Module `hscaffold.model.module.board.cache.exception` re-exports the classes of `board_cache_exceptions.py`: `SEInvalidBoardCacheException(SEInvalidModelException)` first, then `SEBoardCacheDuplicateEntry`, `SEBoardCacheDuplicatePending`, `SEBoardCacheInvalidEntries` and `SEBoardCacheInvalidPending`.\n\nEvery exception is built with `(cause: str, action: str)`. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.\n\nModule `hscaffold.model.module.board.move.enums` holds two `@unique` `StrEnum`s, sorted by name:\n- `BoardMoveOutcome`: `COLUMN_MISSING = \"column-missing\"`, `DEGRADED = \"degraded\"`, `MOVED = \"moved\"`, `NO_ITEM = \"no-item\"`, `NO_TOOL = \"no-tool\"`, `OFF = \"off\"`, `PENDING = \"pending\"`, `UNCHANGED = \"unchanged\"`.\n- `TicketStep`: `MERGED = \"merged\"`, `PLAN_WRITTEN = \"plan-written\"`, `PULL_REQUEST_OPEN = \"pull-request-open\"`, `RUN_STARTED = \"run-started\"`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the column mapping and the column of a parent",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/column/test_column.py",
      "tests/module/board/column/stand_in_tool.py",
      "tests/module/board/column/parent/test_parent.py"
    ],
    "brief": "Write the tests of `module/board/column/`.\n\nFirst, the mapping of the six ticket states to the tool's own columns, read from `project-management.columns`, with the six default names when there is none. REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md) and BR-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) apply. A mapped column the tool lacks means no move, with a message that names the state and the column (UC-F6-02 error flow 4c, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md).\n\nSecond, the column of an epic or a phase, worked out from its children: UC-F6-02 main flow step 6, E-F6-01 Lifecycle (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) and FL-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md). The rule: Done when every child is; Running while one child is planned, running or in review, or some are done; Ready when one can start; Backlog otherwise. A parent whose children only wait never shows as Running (acceptance criterion 6).\n\n- `tests/module/board/column/test_column.py`, `TestBoardColumn`:\n  - `mapping` on a `HarnessConfig` without `columns` gives Backlog, Ready, Planned, Running, In review and Done;\n  - `mapping` with a written `columns` section uses its names, including two states mapped to one column;\n  - `missing` returns the column name when the stand-in lists the state, and None otherwise;\n  - an `SEProjectToolUnreachableError` of `check_columns` propagates.\n  Build the `HarnessConfig` with `HarnessConfig.model_validate` from a dict that has `project`, `languages`, `git`, `project-management` and `ai-tools`, as `tests/module/board/board/creation/conftest.py` does in YAML.\n- `tests/module/board/column/stand_in_tool.py`: one `StandInTool(ProjectToolAdapter)` helper, with `missing: List[TicketState]` returned by `check_columns` and `unreachable: bool` that makes `check_columns` raise `SEProjectToolUnreachableError`. The other operations are minimal. Copy the shape of `tests/module/board/claim/stand_in_tool.py`.\n- `tests/module/board/column/parent/test_parent.py`, `TestParentColumn`, parametrised over the children's states:\n  - no child gives Backlog;\n  - all Done gives Done;\n  - one Planned, one Running or one In review gives Running;\n  - some Done with others in Backlog gives Running;\n  - one Ready with the others in Backlog gives Ready;\n  - only Backlog gives Backlog;\n  - only Backlog and Ready never gives Running.\n\nRules: AGENT.md (Tests: no mocks, real stand-ins in their own file, one `Test<Subject>` class per file).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.board.column.column`:\n- `class BoardColumn`:\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def mapping(self, config: HarnessConfig) -> ColumnMapping`:\n    - `HarnessConfig` comes from `hscaffold.model.core.config.harness.config.config`, and `ColumnMapping` from `hscaffold.model.extension.adapter.pm.column.mapping.mapping`.\n    - It reads `config.project_management.columns`, a `ProjectManagementColumnsConfig` of `hscaffold.model.core.config.pm.column.config` whose fields are `backlog`, `ready`, `planned`, `running`, `in_review` and `done`. When that is None it uses `ProjectManagementColumnsConfig()`, whose defaults are \"Backlog\", \"Ready\", \"Planned\", \"Running\", \"In review\" and \"Done\".\n    - It returns `ColumnMapping(backlog=..., ready=..., planned=..., running=..., in_review=..., done=...)`.\n  - `def missing(self, adapter: ProjectToolAdapter, mapping: ColumnMapping, state: TicketState) -> Optional[str]`:\n    - `ProjectToolAdapter` comes from `hscaffold.extension.adapter.pm.tool`, and `TicketState` from `hscaffold.model.extension.adapter.pm.enums`.\n    - It returns `mapping.column_for(state)` when `adapter.check_columns(mapping)` lists `state`, else None.\n    - It lets the `SEProjectToolError` of the adapter (`hscaffold.model.extension.adapter.pm.exception`) propagate, its `Raises:` naming it.\n\nModule `hscaffold.module.board.column.parent.parent`:\n- `class ParentColumn`:\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def state(self, children: Sequence[TicketState]) -> TicketState` applies these rules in order:\n    1. no child gives `BACKLOG`;\n    2. every child `DONE` gives `DONE`;\n    3. one child `PLANNED`, `RUNNING` or `IN_REVIEW`, or at least one `DONE`, gives `RUNNING`;\n    4. one child `READY` gives `READY`;\n    5. anything else gives `BACKLOG`.\n  - Children only in `BACKLOG` and `READY` never give `RUNNING`.\n\nBoth classes store `self.logger = logger if logger else getLogger(__name__)`, log at DEBUG what they decide and never print.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/board/column` collects the tests. The only collection errors allowed are the imports of `hscaffold.module.board.column` and `hscaffold.model.core.config.pm.column` (not written yet), which are reported. `uv run ruff check tests/module/board/column` passes.",
    "interface": "Module `hscaffold.module.board.column.column`:\n- `class BoardColumn`:\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def mapping(self, config: HarnessConfig) -> ColumnMapping`:\n    - `HarnessConfig` comes from `hscaffold.model.core.config.harness.config.config`, and `ColumnMapping` from `hscaffold.model.extension.adapter.pm.column.mapping.mapping`.\n    - It reads `config.project_management.columns`, a `ProjectManagementColumnsConfig` of `hscaffold.model.core.config.pm.column.config` whose fields are `backlog`, `ready`, `planned`, `running`, `in_review` and `done`. When that is None it uses `ProjectManagementColumnsConfig()`, whose defaults are \"Backlog\", \"Ready\", \"Planned\", \"Running\", \"In review\" and \"Done\".\n    - It returns `ColumnMapping(backlog=..., ready=..., planned=..., running=..., in_review=..., done=...)`.\n  - `def missing(self, adapter: ProjectToolAdapter, mapping: ColumnMapping, state: TicketState) -> Optional[str]`:\n    - `ProjectToolAdapter` comes from `hscaffold.extension.adapter.pm.tool`, and `TicketState` from `hscaffold.model.extension.adapter.pm.enums`.\n    - It returns `mapping.column_for(state)` when `adapter.check_columns(mapping)` lists `state`, else None.\n    - It lets the `SEProjectToolError` of the adapter (`hscaffold.model.extension.adapter.pm.exception`) propagate, its `Raises:` naming it.\n\nModule `hscaffold.module.board.column.parent.parent`:\n- `class ParentColumn`:\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def state(self, children: Sequence[TicketState]) -> TicketState` applies these rules in order:\n    1. no child gives `BACKLOG`;\n    2. every child `DONE` gives `DONE`;\n    3. one child `PLANNED`, `RUNNING` or `IN_REVIEW`, or at least one `DONE`, gives `RUNNING`;\n    4. one child `READY` gives `READY`;\n    5. anything else gives `BACKLOG`.\n  - Children only in `BACKLOG` and `READY` never give `RUNNING`.\n\nBoth classes store `self.logger = logger if logger else getLogger(__name__)`, log at DEBUG what they decide and never print.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the moves of a card, its parents, its closing and the pending replay",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/move/stand_in_tool.py",
      "tests/module/board/move/conftest.py",
      "tests/module/board/move/replay/test_replay.py",
      "tests/module/board/move/parent/test_parent.py",
      "tests/module/board/move/closing/test_closing.py",
      "tests/module/board/move/move/test_order.py",
      "tests/module/board/move/move/test_tracking.py",
      "tests/module/board/move/move/test_unreachable.py",
      "tests/module/board/move/move/test_column.py",
      "tests/module/board/move/move/test_no_tool.py"
    ],
    "brief": "Write the tests of the moves that the ticket commands make, against a stand-in tool per adapter. They follow UC-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), FL-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md), BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), BR-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md) and `move_item` of docs/technical/interfaces/pm-tool.md, which never clears an assignee.\n\nFiles:\n- `stand_in_tool.py` and `conftest.py`, as the interface pins them. Read `tests/module/board/board/creation/conftest.py` and `tests/module/board/claim/stand_in_tool.py` for the shapes. The `root` fixture makes a real Git repository with `git` run as a child process, everything committed.\n- `replay/test_replay.py`, `TestPendingReplay`:\n  - a pending move is replayed and leaves the queue;\n  - a pending move that fails again is kept, and nothing is printed (capsys);\n  - the pending move of the skipped id is left alone;\n  - a pending move of an id without an item is dropped.\n- `parent/test_parent.py`, `TestParentMove` (acceptance criteria 5 and 6):\n  - the epic moves to Running when its first ticket is Planned;\n  - an epic whose tickets are in Backlog or Ready is never moved to Running;\n  - the epic and then the phase move to Done when the last ticket is Done;\n  - a parent move that fails is queued and printed once.\n- `closing/test_closing.py`, `TestBoardClosing`:\n  - the ticket is closed;\n  - the epic is closed when all its tickets are, then the phase when all its epics are, then the milestone of the phase;\n  - a refused close stops the closing, prints one line and leaves the item Done and open in the cache;\n  - an item already closed is not closed again.\n- `move/test_order.py`, `TestOrder` (acceptance criteria 1 and 7, parametrised over every adapter id):\n  - `step` with PLAN_WRITTEN, RUN_STARTED, PULL_REQUEST_OPEN and MERGED moves the card through Planned, Running, In review and Done in that order (the `calls` of the stand-in);\n  - the assignee of the claimed ticket is the same after every move;\n  - a second `step` with the same step makes no call and returns UNCHANGED.\n- `move/test_tracking.py`, `TestTracking` (acceptance criteria 2 and 9):\n  - after the four moves, `git status --porcelain` prints nothing and `.hscaffold/board.json` has the same bytes as before;\n  - the cache file in `.git/hscaffold/board-items.json` uses LF line ends only, and two runs on two fresh repositories give identical bytes.\n- `move/test_unreachable.py`, `TestUnreachable` (acceptance criterion 3, UC-F6-02 error flows 4a and 4b):\n  - with `unreachable` set, `move` returns PENDING without raising, prints exactly one line naming the ticket and the state, and keeps the move pending in the cache;\n  - the next move, with the tool back, replays the pending move first;\n  - with `unauthorized` set, the line names the adapter id and `hscaffold credentials set`.\n- `move/test_column.py`, `TestColumn` (acceptance criterion 4): with `missing=[TicketState.RUNNING]` and a `harness.yaml` mapping `running: Doing`, `move(\"T1.01\", RUNNING)` returns COLUMN_MISSING, makes no move call, queues nothing, and prints one line holding `running` and `Doing`.\n- `move/test_no_tool.py`, `TestNoTool` (acceptance criterion 8): with `project-management.tool: none`, `step` returns NO_TOOL, prints nothing (capsys), writes no cache file and raises nothing. With `modules.board: false`, it returns OFF.\n\nRules: AGENT.md (Tests: real stand-ins, no `unittest.mock`, one `Test<Subject>` class per file; at most five Python files per folder, `conftest.py` aside). No test is async, as the moves are synchronous.\n\nInterface (the tests and the code meet on it): Pinned for this task and for the code it tests.\n\nModule `hscaffold.module.board.move.replay.replay`:\n- `class PendingReplay`:\n  - `def __init__(self, adapter: ProjectToolAdapter, logger: Optional[Logger] = None) -> None`\n  - `def replay(self, cache: BoardCache, register: BoardRegister, skip: str) -> BoardCache` takes each move of `cache.pending` in order, except the one whose `roadmap_id == skip`:\n    - when `register.find(id)` has a `tool_id`, it calls `adapter.move_item(tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved(id, state)`. An `SEProjectToolError` keeps the move pending, logs a WARNING and prints nothing.\n    - a record that is missing or has no `tool_id` drops the move, with a WARNING.\n    - It returns the new cache and never raises.\n\nModule `hscaffold.module.board.move.parent.parent`:\n- `class ParentMove`:\n  - `LINE: ClassVar[str] = \"The move of {item} to {state} is pending: {cause}\"`\n  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n  - `def follow(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache`:\n    - The epic is `register.find(record.parent)`. Its state is `ParentColumn().state(...)` over `cache.state_of(ticket) or TicketState.BACKLOG` for every ticket record whose `parent` is the epic, in register order.\n    - Then the phase is `register.find(epic.parent)`. Its state comes from its epics: the computed state for this epic, and the cache state (or BACKLOG) for the others.\n    - A parent whose computed state differs from `cache.state_of(parent)` is moved with `adapter.move_item(parent.tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved`. An `SEProjectToolError` gives `cache.queued(parent id, state)` and one WARNING line (`LINE`, `LineKind.WARNING`).\n    - A parent that is missing or has no `tool_id` is skipped, with a DEBUG log.\n    - It never raises.\n\nModule `hscaffold.module.board.move.closing.closing`:\n- `class BoardClosing`:\n  - `LINE: ClassVar[str] = \"{item} cannot be closed: {cause} It stays Done.\"`\n  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n  - `def close(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache` closes in this order:\n    1. `adapter.close_item(record.tool_id)`, then `cache.closed_item(record.roadmap_id)`;\n    2. the epic, once every ticket whose `parent` is the epic is closed in the cache (`close_item`, then `closed_item`);\n    3. the phase, once every epic whose `parent` is the phase is closed;\n    4. once the phase is closed, its `milestone`, with `adapter.close_milestone(milestone)`, when `PmCapability.MILESTONES` is in `adapter.CAPABILITIES`.\n  - An item already closed in the cache is not closed again.\n  - A `Degradation` or an `SEProjectToolError` stops the closing. It prints one WARNING line (`LINE`), and the item stays Done and open in the cache (UC-F6-02 7a). It never raises.\n\nModule `hscaffold.module.board.move.move`:\n- `class BoardMove(BoardFlow)`. `BoardFlow` comes from `hscaffold.module.board.flow` and gives `root`, `console` and `harness()`, which raises `SEBoardConfigRefused` and `SEBoardModuleOff`.\n  - The line templates:\n    - `NO_ITEM_LINE: ClassVar[str] = \"No move of {ticket}: it has no item on the board. Create it with hscaffold board create.\"`\n    - `COLUMN_LINE: ClassVar[str] = \"No move of {ticket} to {state}: the column {column!r} is not on {adapter}. Check project-management.columns in harness.yaml.\"`\n    - `PENDING_LINE: ClassVar[str] = \"The move of {ticket} to {state} is pending: {cause} The next move replays it.\"`\n    - `CREDENTIAL_LINE: ClassVar[str] = \"The move of {ticket} to {state} is pending: {adapter} refused the credential. Set it with hscaffold credentials set.\"`\n    - `DEGRADED_LINE: ClassVar[str] = \"{operation}: {reason} Instead: {instead}\"`\n    - `CACHE_LINE: ClassVar[str] = \"The board cache was not written: {cause}\"`\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, board_file: Optional[BoardFile] = None, cache_file: Optional[BoardCacheFile] = None, logger: Optional[Logger] = None) -> None`. `BoardFile` comes from `hscaffold.module.board.board.file.file`. Defaults: `BoardFile(root)`, `BoardCacheFile(root)`, and the adapter built at the first move.\n  - `def state_of(self, step: TicketStep) -> TicketState`, with `match`: PLAN_WRITTEN gives PLANNED, RUN_STARTED gives RUNNING, PULL_REQUEST_OPEN gives IN_REVIEW and MERGED gives DONE.\n  - `def step(self, ticket_id: str, step: TicketStep) -> BoardMoveOutcome` returns `self.move(ticket_id, self.state_of(step))`.\n  - `def move(self, ticket_id: str, state: TicketState) -> BoardMoveOutcome` never raises. It goes through these steps:\n    1. `self.harness()`: `SEBoardModuleOff` gives OFF, with nothing printed. `SEBoardConfigRefused` gives OFF and one WARNING line with its cause.\n    2. `config.project_management.tool` is `ProjectManagementTool.NONE` (a `match`): it returns NO_TOOL, prints nothing and writes no file.\n    3. `mapping = BoardColumn().mapping(config)`. When no adapter was given, `adapter = AdapterLookup().project_tool(config, mapping)` (`hscaffold.extension.adapter.lookup.lookup`).\n    4. `register = board_file.read()`: an `SEBoardCreationFileInvalid` (`hscaffold.module.board.board.exception`), a missing record or a record without `tool_id` gives NO_ITEM and one WARNING line (`NO_ITEM_LINE`).\n    5. `cache = cache_file.read()`, then `cache = PendingReplay(adapter).replay(cache, register, skip=ticket_id)`.\n    6. When `cache.state_of(ticket_id) == state` and no move of the ticket is pending, it returns UNCHANGED: no call for the ticket, and the cache is written.\n    7. When `BoardColumn().missing(adapter, mapping, state)` is not None, it returns COLUMN_MISSING with one WARNING line (`COLUMN_LINE`, naming `state.value` and the column). No move is made and nothing is queued.\n    8. `adapter.move_item(record.tool_id, state)`:\n       - a `BoardItem` gives MOVED and `cache.moved`;\n       - a `Degradation` gives DEGRADED, one WARNING line (`DEGRADED_LINE`) and `cache.moved`;\n       - an `SEProjectToolColumnError` gives COLUMN_MISSING (`COLUMN_LINE`);\n       - an `SEProjectToolUnauthorizedError` gives PENDING, one line (`CREDENTIAL_LINE`) and `cache.queued`;\n       - any other `SEProjectToolError` from `check_columns` or `move_item` (unreachable, refused, transition, rate-limited) gives PENDING, one line (`PENDING_LINE`, with `error.cause`) and `cache.queued`.\n    9. After MOVED or DEGRADED, `cache = ParentMove(adapter, self.console).follow(cache, register, record)`. When `state` is DONE and `config.board` is None or `config.board.close_done` is true, `cache = BoardClosing(adapter, self.console).close(cache, register, record)`.\n    10. `cache_file.write(cache)`: an `SEBoardMoveCacheUnwritable` gives one WARNING line (`CACHE_LINE`), and the outcome is kept.\n  - It prints exactly one line for a failed move of the ticket. It reads the tracked board file and never writes it. It never calls `assign` or `unassign`, and logs no credential.\n\nUsed by these classes and built by other tasks of this plan:\n- `BoardCache` (`hscaffold.model.module.board.cache.cache`): `entries`, `pending`, `find(roadmap_id) -> Optional[CacheEntry]`, `state_of(roadmap_id) -> Optional[TicketState]`, `is_closed(roadmap_id) -> bool`, `moved(roadmap_id, state) -> BoardCache`, `closed_item(roadmap_id) -> BoardCache` and `queued(roadmap_id, state) -> BoardCache`.\n- `PendingMove(roadmap_id: str, state: TicketState)` (`hscaffold.model.module.board.cache.pending.pending`).\n- `BoardMoveOutcome` and `TicketStep` (`hscaffold.model.module.board.move.enums`), with the values `column-missing`, `degraded`, `moved`, `no-item`, `no-tool`, `off`, `pending` and `unchanged`, and `merged`, `plan-written`, `pull-request-open` and `run-started`.\n- `BoardColumn().mapping(config) -> ColumnMapping` and `BoardColumn().missing(adapter, mapping, state) -> Optional[str]` (`hscaffold.module.board.column.column`).\n- `ParentColumn().state(children) -> TicketState` (`hscaffold.module.board.column.parent.parent`).\n- `BoardCacheFile(root)` (`hscaffold.module.board.move.cache.cache`), with `path() -> Path` (`<git-dir>/hscaffold/board-items.json`), `read() -> BoardCache` (never raises) and `write(cache) -> None`, which raises `SEBoardMoveCacheUnwritable` (`hscaffold.module.board.move.exception`).\n- From the prerequisites: `BoardRecord` and `BoardRegister` (T6.01, `find(roadmap_id)`), and `ProjectToolAdapter.move_item`, `check_columns`, `close_item`, `close_milestone` and `CAPABILITIES`.\n\nTest helper `tests/module/board/move/stand_in_tool.py`:\n- `class StandInTool(ProjectToolAdapter)`:\n  - `ID: ClassVar[str] = \"stand-in\"`, `DISPLAY_NAME: ClassVar[str] = \"Stand-in\"`, `CAPABILITIES = frozenset({PmCapability.TRANSITIONS, PmCapability.MILESTONES, PmCapability.ASSIGNEES})`\n  - `def __init__(self, mapping: Optional[ColumnMapping] = None) -> None`\n  - Attributes:\n    - `items: Dict[str, BoardItem]`, by tool id;\n    - `calls: List[str]`, one entry per write: `\"move <tool id> <state value>\"`, `\"close <tool id>\"` or `\"close-milestone <name>\"`;\n    - `unreachable: bool = False`: every operation raises `SEProjectToolUnreachableError(self.ID, operation, \"The tool cannot be reached.\", \"Try again later.\")`;\n    - `unauthorized: bool = False`: `check_columns` and `move_item` raise `SEProjectToolUnauthorizedError`;\n    - `missing: List[TicketState] = []`, returned by `check_columns`;\n    - `refuse_close: bool = False`: `close_item` raises `SEProjectToolRefusedError`;\n    - `degrade_moves: bool = False`: `move_item` returns a `Degradation`.\n  - `move_item` keeps the item's `assignee` and returns the item with `column=state`. `close_item` sets `closed`. The other operations return minimal values.\n  - A stand-in per adapter is `type(\"StandInOfAdapter\", (StandInTool,), {\"ID\": adapter_id, \"DISPLAY_NAME\": adapter_id})()`.\n\nFixtures in `tests/module/board/move/conftest.py`:\n- `ADAPTER_IDS = [\"github-projects\", \"jira\", \"gitlab\", \"linear\", \"notion\", \"shortcut\", \"trello\"]`\n- `adapter_id`, parametrised over `ADAPTER_IDS`.\n- `make_tool(adapter_id)`: a `StandInTool` holding the items `P1`, `E1.1`, `E1.2`, `T1.01` and `T1.02` (parent `E1.1`) and `T1.03` (parent `E1.2`), with tool ids `#1` to `#6`. `T1.01` is assigned to a `ToolAccount` (`hscaffold.model.extension.adapter.pm.tool.account.account`), and the phase has the milestone `P1`.\n- `make_root(folder, tool, columns=None, board=True)`: a Git repository (`git init`, a local user name and email, one commit) holding `harness.yaml` (`project-management.tool` set to `tool`, an optional `columns` mapping, `modules.board` set to `board`) and `.hscaffold/board.json`, the `BoardRegister` of the same records written with `BoardFile`. Everything is committed, so `git status --porcelain` prints nothing.\n- `root`, built from `tmp_path` and `adapter_id`; `tool`; and `console`, a `TerminalConsole()`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/board/move/replay tests/module/board/move/parent tests/module/board/move/closing tests/module/board/move/move` collects the tests. The only collection errors allowed are the imports of `hscaffold.module.board.move`, `hscaffold.module.board.column`, `hscaffold.model.module.board.cache` and `hscaffold.model.module.board.move` (not written yet), which are reported. `uv run ruff check tests/module/board/move` passes.",
    "interface": "Pinned for this task and for the code it tests.\n\nModule `hscaffold.module.board.move.replay.replay`:\n- `class PendingReplay`:\n  - `def __init__(self, adapter: ProjectToolAdapter, logger: Optional[Logger] = None) -> None`\n  - `def replay(self, cache: BoardCache, register: BoardRegister, skip: str) -> BoardCache` takes each move of `cache.pending` in order, except the one whose `roadmap_id == skip`:\n    - when `register.find(id)` has a `tool_id`, it calls `adapter.move_item(tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved(id, state)`. An `SEProjectToolError` keeps the move pending, logs a WARNING and prints nothing.\n    - a record that is missing or has no `tool_id` drops the move, with a WARNING.\n    - It returns the new cache and never raises.\n\nModule `hscaffold.module.board.move.parent.parent`:\n- `class ParentMove`:\n  - `LINE: ClassVar[str] = \"The move of {item} to {state} is pending: {cause}\"`\n  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n  - `def follow(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache`:\n    - The epic is `register.find(record.parent)`. Its state is `ParentColumn().state(...)` over `cache.state_of(ticket) or TicketState.BACKLOG` for every ticket record whose `parent` is the epic, in register order.\n    - Then the phase is `register.find(epic.parent)`. Its state comes from its epics: the computed state for this epic, and the cache state (or BACKLOG) for the others.\n    - A parent whose computed state differs from `cache.state_of(parent)` is moved with `adapter.move_item(parent.tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved`. An `SEProjectToolError` gives `cache.queued(parent id, state)` and one WARNING line (`LINE`, `LineKind.WARNING`).\n    - A parent that is missing or has no `tool_id` is skipped, with a DEBUG log.\n    - It never raises.\n\nModule `hscaffold.module.board.move.closing.closing`:\n- `class BoardClosing`:\n  - `LINE: ClassVar[str] = \"{item} cannot be closed: {cause} It stays Done.\"`\n  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n  - `def close(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache` closes in this order:\n    1. `adapter.close_item(record.tool_id)`, then `cache.closed_item(record.roadmap_id)`;\n    2. the epic, once every ticket whose `parent` is the epic is closed in the cache (`close_item`, then `closed_item`);\n    3. the phase, once every epic whose `parent` is the phase is closed;\n    4. once the phase is closed, its `milestone`, with `adapter.close_milestone(milestone)`, when `PmCapability.MILESTONES` is in `adapter.CAPABILITIES`.\n  - An item already closed in the cache is not closed again.\n  - A `Degradation` or an `SEProjectToolError` stops the closing. It prints one WARNING line (`LINE`), and the item stays Done and open in the cache (UC-F6-02 7a). It never raises.\n\nModule `hscaffold.module.board.move.move`:\n- `class BoardMove(BoardFlow)`. `BoardFlow` comes from `hscaffold.module.board.flow` and gives `root`, `console` and `harness()`, which raises `SEBoardConfigRefused` and `SEBoardModuleOff`.\n  - The line templates:\n    - `NO_ITEM_LINE: ClassVar[str] = \"No move of {ticket}: it has no item on the board. Create it with hscaffold board create.\"`\n    - `COLUMN_LINE: ClassVar[str] = \"No move of {ticket} to {state}: the column {column!r} is not on {adapter}. Check project-management.columns in harness.yaml.\"`\n    - `PENDING_LINE: ClassVar[str] = \"The move of {ticket} to {state} is pending: {cause} The next move replays it.\"`\n    - `CREDENTIAL_LINE: ClassVar[str] = \"The move of {ticket} to {state} is pending: {adapter} refused the credential. Set it with hscaffold credentials set.\"`\n    - `DEGRADED_LINE: ClassVar[str] = \"{operation}: {reason} Instead: {instead}\"`\n    - `CACHE_LINE: ClassVar[str] = \"The board cache was not written: {cause}\"`\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, board_file: Optional[BoardFile] = None, cache_file: Optional[BoardCacheFile] = None, logger: Optional[Logger] = None) -> None`. `BoardFile` comes from `hscaffold.module.board.board.file.file`. Defaults: `BoardFile(root)`, `BoardCacheFile(root)`, and the adapter built at the first move.\n  - `def state_of(self, step: TicketStep) -> TicketState`, with `match`: PLAN_WRITTEN gives PLANNED, RUN_STARTED gives RUNNING, PULL_REQUEST_OPEN gives IN_REVIEW and MERGED gives DONE.\n  - `def step(self, ticket_id: str, step: TicketStep) -> BoardMoveOutcome` returns `self.move(ticket_id, self.state_of(step))`.\n  - `def move(self, ticket_id: str, state: TicketState) -> BoardMoveOutcome` never raises. It goes through these steps:\n    1. `self.harness()`: `SEBoardModuleOff` gives OFF, with nothing printed. `SEBoardConfigRefused` gives OFF and one WARNING line with its cause.\n    2. `config.project_management.tool` is `ProjectManagementTool.NONE` (a `match`): it returns NO_TOOL, prints nothing and writes no file.\n    3. `mapping = BoardColumn().mapping(config)`. When no adapter was given, `adapter = AdapterLookup().project_tool(config, mapping)` (`hscaffold.extension.adapter.lookup.lookup`).\n    4. `register = board_file.read()`: an `SEBoardCreationFileInvalid` (`hscaffold.module.board.board.exception`), a missing record or a record without `tool_id` gives NO_ITEM and one WARNING line (`NO_ITEM_LINE`).\n    5. `cache = cache_file.read()`, then `cache = PendingReplay(adapter).replay(cache, register, skip=ticket_id)`.\n    6. When `cache.state_of(ticket_id) == state` and no move of the ticket is pending, it returns UNCHANGED: no call for the ticket, and the cache is written.\n    7. When `BoardColumn().missing(adapter, mapping, state)` is not None, it returns COLUMN_MISSING with one WARNING line (`COLUMN_LINE`, naming `state.value` and the column). No move is made and nothing is queued.\n    8. `adapter.move_item(record.tool_id, state)`:\n       - a `BoardItem` gives MOVED and `cache.moved`;\n       - a `Degradation` gives DEGRADED, one WARNING line (`DEGRADED_LINE`) and `cache.moved`;\n       - an `SEProjectToolColumnError` gives COLUMN_MISSING (`COLUMN_LINE`);\n       - an `SEProjectToolUnauthorizedError` gives PENDING, one line (`CREDENTIAL_LINE`) and `cache.queued`;\n       - any other `SEProjectToolError` from `check_columns` or `move_item` (unreachable, refused, transition, rate-limited) gives PENDING, one line (`PENDING_LINE`, with `error.cause`) and `cache.queued`.\n    9. After MOVED or DEGRADED, `cache = ParentMove(adapter, self.console).follow(cache, register, record)`. When `state` is DONE and `config.board` is None or `config.board.close_done` is true, `cache = BoardClosing(adapter, self.console).close(cache, register, record)`.\n    10. `cache_file.write(cache)`: an `SEBoardMoveCacheUnwritable` gives one WARNING line (`CACHE_LINE`), and the outcome is kept.\n  - It prints exactly one line for a failed move of the ticket. It reads the tracked board file and never writes it. It never calls `assign` or `unassign`, and logs no credential.\n\nUsed by these classes and built by other tasks of this plan:\n- `BoardCache` (`hscaffold.model.module.board.cache.cache`): `entries`, `pending`, `find(roadmap_id) -> Optional[CacheEntry]`, `state_of(roadmap_id) -> Optional[TicketState]`, `is_closed(roadmap_id) -> bool`, `moved(roadmap_id, state) -> BoardCache`, `closed_item(roadmap_id) -> BoardCache` and `queued(roadmap_id, state) -> BoardCache`.\n- `PendingMove(roadmap_id: str, state: TicketState)` (`hscaffold.model.module.board.cache.pending.pending`).\n- `BoardMoveOutcome` and `TicketStep` (`hscaffold.model.module.board.move.enums`), with the values `column-missing`, `degraded`, `moved`, `no-item`, `no-tool`, `off`, `pending` and `unchanged`, and `merged`, `plan-written`, `pull-request-open` and `run-started`.\n- `BoardColumn().mapping(config) -> ColumnMapping` and `BoardColumn().missing(adapter, mapping, state) -> Optional[str]` (`hscaffold.module.board.column.column`).\n- `ParentColumn().state(children) -> TicketState` (`hscaffold.module.board.column.parent.parent`).\n- `BoardCacheFile(root)` (`hscaffold.module.board.move.cache.cache`), with `path() -> Path` (`<git-dir>/hscaffold/board-items.json`), `read() -> BoardCache` (never raises) and `write(cache) -> None`, which raises `SEBoardMoveCacheUnwritable` (`hscaffold.module.board.move.exception`).\n- From the prerequisites: `BoardRecord` and `BoardRegister` (T6.01, `find(roadmap_id)`), and `ProjectToolAdapter.move_item`, `check_columns`, `close_item`, `close_milestone` and `CAPABILITIES`.\n\nTest helper `tests/module/board/move/stand_in_tool.py`:\n- `class StandInTool(ProjectToolAdapter)`:\n  - `ID: ClassVar[str] = \"stand-in\"`, `DISPLAY_NAME: ClassVar[str] = \"Stand-in\"`, `CAPABILITIES = frozenset({PmCapability.TRANSITIONS, PmCapability.MILESTONES, PmCapability.ASSIGNEES})`\n  - `def __init__(self, mapping: Optional[ColumnMapping] = None) -> None`\n  - Attributes:\n    - `items: Dict[str, BoardItem]`, by tool id;\n    - `calls: List[str]`, one entry per write: `\"move <tool id> <state value>\"`, `\"close <tool id>\"` or `\"close-milestone <name>\"`;\n    - `unreachable: bool = False`: every operation raises `SEProjectToolUnreachableError(self.ID, operation, \"The tool cannot be reached.\", \"Try again later.\")`;\n    - `unauthorized: bool = False`: `check_columns` and `move_item` raise `SEProjectToolUnauthorizedError`;\n    - `missing: List[TicketState] = []`, returned by `check_columns`;\n    - `refuse_close: bool = False`: `close_item` raises `SEProjectToolRefusedError`;\n    - `degrade_moves: bool = False`: `move_item` returns a `Degradation`.\n  - `move_item` keeps the item's `assignee` and returns the item with `column=state`. `close_item` sets `closed`. The other operations return minimal values.\n  - A stand-in per adapter is `type(\"StandInOfAdapter\", (StandInTool,), {\"ID\": adapter_id, \"DISPLAY_NAME\": adapter_id})()`.\n\nFixtures in `tests/module/board/move/conftest.py`:\n- `ADAPTER_IDS = [\"github-projects\", \"jira\", \"gitlab\", \"linear\", \"notion\", \"shortcut\", \"trello\"]`\n- `adapter_id`, parametrised over `ADAPTER_IDS`.\n- `make_tool(adapter_id)`: a `StandInTool` holding the items `P1`, `E1.1`, `E1.2`, `T1.01` and `T1.02` (parent `E1.1`) and `T1.03` (parent `E1.2`), with tool ids `#1` to `#6`. `T1.01` is assigned to a `ToolAccount` (`hscaffold.model.extension.adapter.pm.tool.account.account`), and the phase has the milestone `P1`.\n- `make_root(folder, tool, columns=None, board=True)`: a Git repository (`git init`, a local user name and email, one commit) holding `harness.yaml` (`project-management.tool` set to `tool`, an optional `columns` mapping, `modules.board` set to `board`) and `.hscaffold/board.json`, the `BoardRegister` of the same records written with `BoardFile`. Everything is committed, so `git status --porcelain` prints nothing.\n- `root`, built from `tmp_path` and `adapter_id`; `tool`; and `console`, a `TerminalConsole()`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: the untracked cache file and the move errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/move/cache/test_cache.py",
      "tests/module/board/move/exception/test_board_move_errors.py"
    ],
    "brief": "Write the tests of the file of the local, untracked board cache. BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) says the columns and the closed items live in a local cache outside the working tree. E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) gives the path `.git/hscaffold/board-items.json` (Proposed). UC-F6-02 error flow 5a (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) says a missing or damaged cache is rebuilt. The Platforms budget (docs/specs/05-non-functional/platforms.md) wants the same bytes on every system. Also write the tests of the errors of the move module.\n\n- `tests/module/board/move/cache/test_cache.py`, `TestBoardCacheFile`, on `tmp_path`:\n  - `path()` is `root/.git/hscaffold/board-items.json` when `.git` is a folder. When `.git` is a file whose line is `gitdir: <folder>`, it is `<folder>/hscaffold/board-items.json`, a relative folder being resolved against the root;\n  - `read()` of a missing file gives an empty `BoardCache`;\n  - `read()` of a file that is not JSON, or does not validate, gives an empty `BoardCache` without raising;\n  - `write()` then `read()` round-trips a cache with entries and pending moves;\n  - the bytes written are exactly the JSON of the cache with `indent=2` and sorted keys, kebab-case keys, a final LF and no CR;\n  - `write()` into a path that cannot be created (a file where the `hscaffold` folder should be) raises `SEBoardMoveCacheUnwritable`, whose message names no content.\n- `tests/module/board/move/exception/test_board_move_errors.py`, `TestBoardMoveErrors`:\n  - `SEBoardMoveError` subclasses `SEBoardError`;\n  - `SEBoardMoveCacheUnwritable` subclasses `SEBoardMoveError`;\n  - the exit code of both is `ExitCode.FAILURE`;\n  - both are importable from `hscaffold.module.board.move.exception`, whose `__all__` is sorted.\n  Read `tests/module/board/exception/test_board_errors.py` for the style.\n\nRules: AGENT.md (Tests; Data and enums: `encoding=\"utf-8\"`).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.board.move.exception` re-exports, in a sorted `__all__`, the classes of `board_move_errors.py`:\n- `SEBoardMoveError(SEBoardError)`. `SEBoardError` comes from `hscaffold.module.board.exception`, and the class inherits its `EXIT_CODE`, `ExitCode.FAILURE`.\n- `SEBoardMoveCacheUnwritable(SEBoardMoveError)`.\nBoth are built with `(cause: str, action: str)`.\n\nModule `hscaffold.module.board.move.cache.cache`:\n- `class BoardCacheFile`:\n  - `FOLDER: ClassVar[str] = \"hscaffold\"`\n  - `NAME: ClassVar[str] = \"board-items.json\"`\n  - `GIT_DIR_PREFIX: ClassVar[str] = \"gitdir:\"`\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`\n  - `def path(self) -> Path` returns `<git-dir>/hscaffold/board-items.json`. The Git folder is `root/.git` when that is a folder, else the folder its `gitdir:` line names, a relative one resolved against the root (as `ClaimFile` of `hscaffold.module.board.claim.file.file` finds it).\n  - `def read(self) -> BoardCache` never raises:\n    - a missing file gives `BoardCache()`;\n    - a file that cannot be read (`OSError`), is not JSON (`ValueError`) or does not validate (`SEInvalidModelException` of `hscaffold.core.exception.base_exceptions`, or pydantic's `ValidationError`) logs a WARNING with the type of the error only, and gives `BoardCache()`: the cache is rebuilt.\n  - `def write(self, cache: BoardCache) -> None` creates the folder and writes `json.dumps(cache.model_dump(mode=\"json\", by_alias=True), indent=2, sort_keys=True) + \"\\n\"`, in UTF-8 with LF line ends only (`newline=\"\\n\"`), so the bytes are the same on every system. An `OSError` is logged at ERROR, then raised as `SEBoardMoveCacheUnwritable`, whose cause names the path and never the content, chained `from error`.\n\nUsed from another task of this plan: `BoardCache` of `hscaffold.model.module.board.cache.cache`, with its fields `entries: List[CacheEntry]` and `pending: List[PendingMove]`, kebab-case keys (`roadmap-id`, `column`, `closed`, `state`).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/board/move/cache tests/module/board/move/exception` collects the tests. The only collection errors allowed are the imports of `hscaffold.module.board.move` and `hscaffold.model.module.board.cache` (not written yet), which are reported. `uv run ruff check` passes on both files.",
    "interface": "Module `hscaffold.module.board.move.exception` re-exports, in a sorted `__all__`, the classes of `board_move_errors.py`:\n- `SEBoardMoveError(SEBoardError)`. `SEBoardError` comes from `hscaffold.module.board.exception`, and the class inherits its `EXIT_CODE`, `ExitCode.FAILURE`.\n- `SEBoardMoveCacheUnwritable(SEBoardMoveError)`.\nBoth are built with `(cause: str, action: str)`.\n\nModule `hscaffold.module.board.move.cache.cache`:\n- `class BoardCacheFile`:\n  - `FOLDER: ClassVar[str] = \"hscaffold\"`\n  - `NAME: ClassVar[str] = \"board-items.json\"`\n  - `GIT_DIR_PREFIX: ClassVar[str] = \"gitdir:\"`\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`\n  - `def path(self) -> Path` returns `<git-dir>/hscaffold/board-items.json`. The Git folder is `root/.git` when that is a folder, else the folder its `gitdir:` line names, a relative one resolved against the root (as `ClaimFile` of `hscaffold.module.board.claim.file.file` finds it).\n  - `def read(self) -> BoardCache` never raises:\n    - a missing file gives `BoardCache()`;\n    - a file that cannot be read (`OSError`), is not JSON (`ValueError`) or does not validate (`SEInvalidModelException` of `hscaffold.core.exception.base_exceptions`, or pydantic's `ValidationError`) logs a WARNING with the type of the error only, and gives `BoardCache()`: the cache is rebuilt.\n  - `def write(self, cache: BoardCache) -> None` creates the folder and writes `json.dumps(cache.model_dump(mode=\"json\", by_alias=True), indent=2, sort_keys=True) + \"\\n\"`, in UTF-8 with LF line ends only (`newline=\"\\n\"`), so the bytes are the same on every system. An `OSError` is logged at ERROR, then raised as `SEBoardMoveCacheUnwritable`, whose cause names the path and never the content, chained `from error`.\n\nUsed from another task of this plan: `BoardCache` of `hscaffold.model.module.board.cache.cache`, with its fields `entries: List[CacheEntry]` and `pending: List[PendingMove]`, kebab-case keys (`roadmap-id`, `column`, `closed`, `state`).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Build the project-management.columns section",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/pm/column/__init__.py",
      "src/hscaffold/model/core/config/pm/column/config.py",
      "src/hscaffold/model/core/config/pm/column/exception/__init__.py",
      "src/hscaffold/model/core/config/pm/column/exception/project_management_columns_config_exceptions.py",
      "src/hscaffold/model/core/config/pm/config.py"
    ],
    "brief": "Add the model of the `project-management.columns` section of `harness.yaml` to `src/hscaffold/model/core/config/pm/column/`, and the optional `columns` field to `ProjectManagementConfig`. The section maps each ticket state to the tool's own column, and the six default names apply when it is absent (REQ-T04-05, docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md). Two states may share one column (BR-F6-06, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md).\n\nFollow AGENT.md: Pydantic models (D37), exceptions grouped in `<model>_exceptions.py` with the base first and re-exported in a sorted `__all__`, docstrings with `Attributes:` for every field and constant, no logging in `model/`, British English. Copy the shape of `src/hscaffold/model/core/config/pm/config.py` and its `exception/` package. `harness.yaml` without `columns` must load exactly as before, so `columns` defaults to None and is never written unless set. Pass the tests of K01 unchanged.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.pm.column.config`:\n- `class ProjectManagementColumnsConfig(HarnessSection)`. `HarnessSection` comes from `hscaffold.model.core.config.harness_section`: kebab-case keys (D38), unknown keys refused, frozen, defaults validated.\n  - `SECTION: ClassVar[str] = \"project-management.columns\"`\n  - `backlog: str = Field(default=\"Backlog\", description=...)`, key `backlog`\n  - `ready: str = Field(default=\"Ready\", ...)`, key `ready`\n  - `planned: str = Field(default=\"Planned\", ...)`, key `planned`\n  - `running: str = Field(default=\"Running\", ...)`, key `running`\n  - `in_review: str = Field(default=\"In review\", ...)`, key `in-review`\n  - `done: str = Field(default=\"Done\", ...)`, key `done`\n  - Validators `validate_backlog`, `validate_ready`, `validate_planned`, `validate_running`, `validate_in_review` and `validate_done`, each `@field_validator(<field>, mode=\"before\")` with the signature `(cls, value: JsonValue) -> JsonValue`:\n    - `None` gives the field's default;\n    - a string is stripped;\n    - a non-string (a `bool` included) or an empty or blank string raises `SEProjectManagementColumnsConfigInvalid<Field>`. Its cause is `\"Invalid project-management.columns.<key>: {value!r}.\"` and its action `\"Must be a non-empty column name.\"`.\n  - Two states may name the same column. An unknown key such as `review` raises `SEHarnessConfigUnknownKey`, from `hscaffold.model.core.config.harness.config.exception`, through `HarnessSection.validate_keys`.\n\nModule `hscaffold.model.core.config.pm.column.exception` re-exports, in a sorted `__all__`, the classes of `project_management_columns_config_exceptions.py`:\n- `SEInvalidProjectManagementColumnsConfigException(SEInvalidModelException)`, first. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.\n- `SEProjectManagementColumnsConfigInvalidBacklog`, `SEProjectManagementColumnsConfigInvalidDone`, `SEProjectManagementColumnsConfigInvalidInReview`, `SEProjectManagementColumnsConfigInvalidPlanned`, `SEProjectManagementColumnsConfigInvalidReady` and `SEProjectManagementColumnsConfigInvalidRunning`. Each subclasses `SEInvalidProjectManagementColumnsConfigException` and is built with `(cause: str, action: str)`.\n\nChanged: `hscaffold.model.core.config.pm.config.ProjectManagementConfig` gains `columns: Optional[ProjectManagementColumnsConfig] = Field(default=None, description=\"The column of each ticket state, absent unless written.\")`, key `columns`. A mapping is validated as a `ProjectManagementColumnsConfig`. A section without `columns` loads as before, with `columns` None.",
    "done_when": "`uv run pytest tests/model/core/config/pm tests/model/core/config/harness -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/core/config/pm` and `uv run mypy src` report nothing.",
    "interface": "Module `hscaffold.model.core.config.pm.column.config`:\n- `class ProjectManagementColumnsConfig(HarnessSection)`. `HarnessSection` comes from `hscaffold.model.core.config.harness_section`: kebab-case keys (D38), unknown keys refused, frozen, defaults validated.\n  - `SECTION: ClassVar[str] = \"project-management.columns\"`\n  - `backlog: str = Field(default=\"Backlog\", description=...)`, key `backlog`\n  - `ready: str = Field(default=\"Ready\", ...)`, key `ready`\n  - `planned: str = Field(default=\"Planned\", ...)`, key `planned`\n  - `running: str = Field(default=\"Running\", ...)`, key `running`\n  - `in_review: str = Field(default=\"In review\", ...)`, key `in-review`\n  - `done: str = Field(default=\"Done\", ...)`, key `done`\n  - Validators `validate_backlog`, `validate_ready`, `validate_planned`, `validate_running`, `validate_in_review` and `validate_done`, each `@field_validator(<field>, mode=\"before\")` with the signature `(cls, value: JsonValue) -> JsonValue`:\n    - `None` gives the field's default;\n    - a string is stripped;\n    - a non-string (a `bool` included) or an empty or blank string raises `SEProjectManagementColumnsConfigInvalid<Field>`. Its cause is `\"Invalid project-management.columns.<key>: {value!r}.\"` and its action `\"Must be a non-empty column name.\"`.\n  - Two states may name the same column. An unknown key such as `review` raises `SEHarnessConfigUnknownKey`, from `hscaffold.model.core.config.harness.config.exception`, through `HarnessSection.validate_keys`.\n\nModule `hscaffold.model.core.config.pm.column.exception` re-exports, in a sorted `__all__`, the classes of `project_management_columns_config_exceptions.py`:\n- `SEInvalidProjectManagementColumnsConfigException(SEInvalidModelException)`, first. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.\n- `SEProjectManagementColumnsConfigInvalidBacklog`, `SEProjectManagementColumnsConfigInvalidDone`, `SEProjectManagementColumnsConfigInvalidInReview`, `SEProjectManagementColumnsConfigInvalidPlanned`, `SEProjectManagementColumnsConfigInvalidReady` and `SEProjectManagementColumnsConfigInvalidRunning`. Each subclasses `SEInvalidProjectManagementColumnsConfigException` and is built with `(cause: str, action: str)`.\n\nChanged: `hscaffold.model.core.config.pm.config.ProjectManagementConfig` gains `columns: Optional[ProjectManagementColumnsConfig] = Field(default=None, description=\"The column of each ticket state, absent unless written.\")`, key `columns`. A mapping is validated as a `ProjectManagementColumnsConfig`. A section without `columns` loads as before, with `columns` None.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Build the board section and board.close-done",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/core/config/board/__init__.py",
      "src/hscaffold/model/core/config/board/config.py",
      "src/hscaffold/model/core/config/board/exception/__init__.py",
      "src/hscaffold/model/core/config/board/exception/board_config_exceptions.py",
      "src/hscaffold/model/core/config/harness/config/config.py"
    ],
    "brief": "Add the model of the `board` section of `harness.yaml` to `src/hscaffold/model/core/config/board/`, with its setting `close-done`, and the optional `board` field to `HarnessConfig`. UC-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md, Commands and configuration) says `board.close-done` is `true` by default and closes the items of what is done (Proposed, followed as written).\n\nFollow AGENT.md: Pydantic models, a validator that refuses anything that is not a `bool`, grouped exceptions re-exported in a sorted `__all__`, docstrings, no logging in `model/`. Copy the shape of `src/hscaffold/model/core/config/pm/config.py`. In `HarnessConfig`, add the field beside the other optional sections (`rules`, `specs`, `gui`, `team`), absent unless written. Update its `Attributes:` and keep every existing validator unchanged. Pass the tests of K02.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.board.config`:\n- `class BoardConfig(HarnessSection)`. `HarnessSection` comes from `hscaffold.model.core.config.harness_section`: kebab-case keys, unknown keys refused, frozen, defaults validated.\n  - `SECTION: ClassVar[str] = \"board\"`\n  - `close_done: bool = Field(default=True, description=\"Whether the items of what is done are closed.\")`, key `close-done`\n  - `validate_close_done`, a `@field_validator(\"close_done\", mode=\"before\")` with the signature `(cls, value: JsonValue) -> JsonValue`: `None` gives True and a `bool` is kept. Anything else (an int, a string, a list) raises `SEBoardConfigInvalidCloseDone`, with the cause `\"Invalid board.close-done: {value!r}.\"` and the action `\"Must be true or false.\"`.\n\nModule `hscaffold.model.core.config.board.exception` re-exports, in a sorted `__all__`, the classes of `board_config_exceptions.py`:\n- `SEInvalidBoardConfigException(SEInvalidModelException)`, first. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.\n- `SEBoardConfigInvalidCloseDone(SEInvalidBoardConfigException)`, built with `(cause: str, action: str)`.\n\nChanged: `hscaffold.model.core.config.harness.config.config.HarnessConfig` gains `board: Optional[BoardConfig] = Field(default=None, description=\"The board section, absent unless written.\")`, key `board`. A `harness.yaml` without `board` loads as before.\n\nUnknown keys raise `SEHarnessConfigUnknownKey`, from `hscaffold.model.core.config.harness.config.exception`.",
    "done_when": "`uv run pytest tests/model/core/config -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src` report nothing.",
    "interface": "Module `hscaffold.model.core.config.board.config`:\n- `class BoardConfig(HarnessSection)`. `HarnessSection` comes from `hscaffold.model.core.config.harness_section`: kebab-case keys, unknown keys refused, frozen, defaults validated.\n  - `SECTION: ClassVar[str] = \"board\"`\n  - `close_done: bool = Field(default=True, description=\"Whether the items of what is done are closed.\")`, key `close-done`\n  - `validate_close_done`, a `@field_validator(\"close_done\", mode=\"before\")` with the signature `(cls, value: JsonValue) -> JsonValue`: `None` gives True and a `bool` is kept. Anything else (an int, a string, a list) raises `SEBoardConfigInvalidCloseDone`, with the cause `\"Invalid board.close-done: {value!r}.\"` and the action `\"Must be true or false.\"`.\n\nModule `hscaffold.model.core.config.board.exception` re-exports, in a sorted `__all__`, the classes of `board_config_exceptions.py`:\n- `SEInvalidBoardConfigException(SEInvalidModelException)`, first. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.\n- `SEBoardConfigInvalidCloseDone(SEInvalidBoardConfigException)`, built with `(cause: str, action: str)`.\n\nChanged: `hscaffold.model.core.config.harness.config.config.HarnessConfig` gains `board: Optional[BoardConfig] = Field(default=None, description=\"The board section, absent unless written.\")`, key `board`. A `harness.yaml` without `board` loads as before.\n\nUnknown keys raise `SEHarnessConfigUnknownKey`, from `hscaffold.model.core.config.harness.config.exception`.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Build the board cache models and the move enums",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/module/board/cache/__init__.py",
      "src/hscaffold/model/module/board/cache/cache.py",
      "src/hscaffold/model/module/board/cache/exception/__init__.py",
      "src/hscaffold/model/module/board/cache/exception/board_cache_exceptions.py",
      "src/hscaffold/model/module/board/cache/entry/__init__.py",
      "src/hscaffold/model/module/board/cache/entry/entry.py",
      "src/hscaffold/model/module/board/cache/entry/exception/__init__.py",
      "src/hscaffold/model/module/board/cache/entry/exception/cache_entry_exceptions.py",
      "src/hscaffold/model/module/board/cache/pending/__init__.py",
      "src/hscaffold/model/module/board/cache/pending/pending.py",
      "src/hscaffold/model/module/board/cache/pending/exception/__init__.py",
      "src/hscaffold/model/module/board/cache/pending/exception/pending_move_exceptions.py",
      "src/hscaffold/model/module/board/move/__init__.py",
      "src/hscaffold/model/module/board/move/enums.py"
    ],
    "brief": "Add the models of the local, untracked board cache to `src/hscaffold/model/module/board/cache/`: each item's column and closed flag, and the pending moves. E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) says `column` and `closed` are \"In the cache only\", with the pending moves. BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) applies too. Also add the enums of the moves to `src/hscaffold/model/module/board/move/enums.py`. UC-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) gives the steps and the outcomes of a move.\n\nFollow AGENT.md: Pydantic models (D37) with a `Field(description=...)` and a validator per field, each raising its own exception; `extra=\"forbid\"` and `frozen=True`; enums `@unique`, sorted by name, with their members under `Attributes:`; no logging; models import only `hscaffold.model` and `hscaffold.core.exception`. Copy the shape of `src/hscaffold/model/module/board/record/record.py`, and of its `exception/` package. The methods return new models and never change the one they are called on. Pass the tests of K03.\n\nInterface (the tests and the code meet on it): All three models share the config of `BoardRecord` (`hscaffold.model.module.board.record.record`): `extra=\"forbid\"`, `frozen=True`, `validate_default=True`, `alias_generator=lambda name: name.replace(\"_\", \"-\")`, with read by alias and by name, and kebab-case keys written.\n\nModule `hscaffold.model.module.board.cache.entry.entry`:\n- `class CacheEntry(BaseModel)`:\n  - `roadmap_id: str`, key `roadmap-id`. It is stripped and must match `BoardRecord.ROADMAP_ID_PATTERN`; anything else raises `SECacheEntryInvalidRoadmapId`.\n  - `column: Optional[TicketState] = None`. `TicketState` comes from `hscaffold.model.extension.adapter.pm.enums`. A string value is turned into a `TicketState`; an unknown value or a non-string raises `SECacheEntryInvalidColumn`.\n  - `closed: bool = False`. `None` gives False; a non-bool raises `SECacheEntryInvalidClosed`.\n- Module `hscaffold.model.module.board.cache.entry.exception` re-exports (sorted `__all__`) the classes of `cache_entry_exceptions.py`: `SEInvalidCacheEntryException(SEInvalidModelException)` first, then `SECacheEntryInvalidClosed`, `SECacheEntryInvalidColumn` and `SECacheEntryInvalidRoadmapId`.\n\nModule `hscaffold.model.module.board.cache.pending.pending`:\n- `class PendingMove(BaseModel)`:\n  - `roadmap_id: str`, key `roadmap-id`, with the same rule; a bad one raises `SEPendingMoveInvalidRoadmapId`.\n  - `state: TicketState`, required. An unknown value raises `SEPendingMoveInvalidState`.\n- Module `hscaffold.model.module.board.cache.pending.exception` re-exports the classes of `pending_move_exceptions.py`: `SEInvalidPendingMoveException(SEInvalidModelException)` first, then `SEPendingMoveInvalidRoadmapId` and `SEPendingMoveInvalidState`.\n\nModule `hscaffold.model.module.board.cache.cache`:\n- `class BoardCache(BaseModel)`:\n  - `entries: List[CacheEntry] = []`. `None` gives []; a non-list raises `SEBoardCacheInvalidEntries`.\n  - `pending: List[PendingMove] = []`. `None` gives []; a non-list raises `SEBoardCacheInvalidPending`.\n  - `@model_validator(mode=\"after\")`: two entries with one roadmap id raise `SEBoardCacheDuplicateEntry`, and two pending moves with one roadmap id raise `SEBoardCacheDuplicatePending`.\n  - `def find(self, roadmap_id: str) -> Optional[CacheEntry]`\n  - `def state_of(self, roadmap_id: str) -> Optional[TicketState]`: the column of the entry, or None when there is no entry.\n  - `def is_closed(self, roadmap_id: str) -> bool`: False when there is no entry.\n  - `def moved(self, roadmap_id: str, state: TicketState) -> BoardCache`: a new cache whose entry has `column=state`. The `closed` flag is kept, a missing entry is added, the pending move of that id is removed and the entries are sorted by `roadmap_id`.\n  - `def closed_item(self, roadmap_id: str) -> BoardCache`: a new cache whose entry has `closed=True`. A missing entry is added with `column` None, and the entries are sorted.\n  - `def queued(self, roadmap_id: str, state: TicketState) -> BoardCache`: a new cache whose earlier pending move of that id is replaced by `PendingMove(roadmap_id, state)`, put last. The entries are unchanged.\n- Module `hscaffold.model.module.board.cache.exception` re-exports the classes of `board_cache_exceptions.py`: `SEInvalidBoardCacheException(SEInvalidModelException)` first, then `SEBoardCacheDuplicateEntry`, `SEBoardCacheDuplicatePending`, `SEBoardCacheInvalidEntries` and `SEBoardCacheInvalidPending`.\n\nEvery exception is built with `(cause: str, action: str)`. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.\n\nModule `hscaffold.model.module.board.move.enums` holds two `@unique` `StrEnum`s, sorted by name:\n- `BoardMoveOutcome`: `COLUMN_MISSING = \"column-missing\"`, `DEGRADED = \"degraded\"`, `MOVED = \"moved\"`, `NO_ITEM = \"no-item\"`, `NO_TOOL = \"no-tool\"`, `OFF = \"off\"`, `PENDING = \"pending\"`, `UNCHANGED = \"unchanged\"`.\n- `TicketStep`: `MERGED = \"merged\"`, `PLAN_WRITTEN = \"plan-written\"`, `PULL_REQUEST_OPEN = \"pull-request-open\"`, `RUN_STARTED = \"run-started\"`.",
    "done_when": "`uv run pytest tests/model/module/board -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/module/board` and `uv run mypy src` report nothing.",
    "interface": "All three models share the config of `BoardRecord` (`hscaffold.model.module.board.record.record`): `extra=\"forbid\"`, `frozen=True`, `validate_default=True`, `alias_generator=lambda name: name.replace(\"_\", \"-\")`, with read by alias and by name, and kebab-case keys written.\n\nModule `hscaffold.model.module.board.cache.entry.entry`:\n- `class CacheEntry(BaseModel)`:\n  - `roadmap_id: str`, key `roadmap-id`. It is stripped and must match `BoardRecord.ROADMAP_ID_PATTERN`; anything else raises `SECacheEntryInvalidRoadmapId`.\n  - `column: Optional[TicketState] = None`. `TicketState` comes from `hscaffold.model.extension.adapter.pm.enums`. A string value is turned into a `TicketState`; an unknown value or a non-string raises `SECacheEntryInvalidColumn`.\n  - `closed: bool = False`. `None` gives False; a non-bool raises `SECacheEntryInvalidClosed`.\n- Module `hscaffold.model.module.board.cache.entry.exception` re-exports (sorted `__all__`) the classes of `cache_entry_exceptions.py`: `SEInvalidCacheEntryException(SEInvalidModelException)` first, then `SECacheEntryInvalidClosed`, `SECacheEntryInvalidColumn` and `SECacheEntryInvalidRoadmapId`.\n\nModule `hscaffold.model.module.board.cache.pending.pending`:\n- `class PendingMove(BaseModel)`:\n  - `roadmap_id: str`, key `roadmap-id`, with the same rule; a bad one raises `SEPendingMoveInvalidRoadmapId`.\n  - `state: TicketState`, required. An unknown value raises `SEPendingMoveInvalidState`.\n- Module `hscaffold.model.module.board.cache.pending.exception` re-exports the classes of `pending_move_exceptions.py`: `SEInvalidPendingMoveException(SEInvalidModelException)` first, then `SEPendingMoveInvalidRoadmapId` and `SEPendingMoveInvalidState`.\n\nModule `hscaffold.model.module.board.cache.cache`:\n- `class BoardCache(BaseModel)`:\n  - `entries: List[CacheEntry] = []`. `None` gives []; a non-list raises `SEBoardCacheInvalidEntries`.\n  - `pending: List[PendingMove] = []`. `None` gives []; a non-list raises `SEBoardCacheInvalidPending`.\n  - `@model_validator(mode=\"after\")`: two entries with one roadmap id raise `SEBoardCacheDuplicateEntry`, and two pending moves with one roadmap id raise `SEBoardCacheDuplicatePending`.\n  - `def find(self, roadmap_id: str) -> Optional[CacheEntry]`\n  - `def state_of(self, roadmap_id: str) -> Optional[TicketState]`: the column of the entry, or None when there is no entry.\n  - `def is_closed(self, roadmap_id: str) -> bool`: False when there is no entry.\n  - `def moved(self, roadmap_id: str, state: TicketState) -> BoardCache`: a new cache whose entry has `column=state`. The `closed` flag is kept, a missing entry is added, the pending move of that id is removed and the entries are sorted by `roadmap_id`.\n  - `def closed_item(self, roadmap_id: str) -> BoardCache`: a new cache whose entry has `closed=True`. A missing entry is added with `column` None, and the entries are sorted.\n  - `def queued(self, roadmap_id: str, state: TicketState) -> BoardCache`: a new cache whose earlier pending move of that id is replaced by `PendingMove(roadmap_id, state)`, put last. The entries are unchanged.\n- Module `hscaffold.model.module.board.cache.exception` re-exports the classes of `board_cache_exceptions.py`: `SEInvalidBoardCacheException(SEInvalidModelException)` first, then `SEBoardCacheDuplicateEntry`, `SEBoardCacheDuplicatePending`, `SEBoardCacheInvalidEntries` and `SEBoardCacheInvalidPending`.\n\nEvery exception is built with `(cause: str, action: str)`. `SEInvalidModelException` comes from `hscaffold.core.exception.base_exceptions`.\n\nModule `hscaffold.model.module.board.move.enums` holds two `@unique` `StrEnum`s, sorted by name:\n- `BoardMoveOutcome`: `COLUMN_MISSING = \"column-missing\"`, `DEGRADED = \"degraded\"`, `MOVED = \"moved\"`, `NO_ITEM = \"no-item\"`, `NO_TOOL = \"no-tool\"`, `OFF = \"off\"`, `PENDING = \"pending\"`, `UNCHANGED = \"unchanged\"`.\n- `TicketStep`: `MERGED = \"merged\"`, `PLAN_WRITTEN = \"plan-written\"`, `PULL_REQUEST_OPEN = \"pull-request-open\"`, `RUN_STARTED = \"run-started\"`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Build the column mapping and the column of a parent",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K07"
    ],
    "files": [
      "src/hscaffold/module/board/column/__init__.py",
      "src/hscaffold/module/board/column/column.py",
      "src/hscaffold/module/board/column/parent/__init__.py",
      "src/hscaffold/module/board/column/parent/parent.py"
    ],
    "brief": "Build `src/hscaffold/module/board/column/`, which holds two pieces.\n\n- `BoardColumn` turns `project-management.columns` into the `ColumnMapping` every adapter uses, with the six default names when the section is absent. REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md) and BR-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) apply. It also tells which mapped column the tool lacks, so that no move is made (UC-F6-02 error flow 4c, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md; `check_columns` of docs/technical/interfaces/pm-tool.md).\n- `ParentColumn` works out the column of an epic or a phase from its children (UC-F6-02 main flow step 6, E-F6-01 Lifecycle in docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md, FL-F6-01 in docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md).\n\nFollow AGENT.md and the layers of D54 (docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md): `module` uses `extension`, `core` and `model` only. Each class takes its logger last and stores it itself. Every function of several statements logs at DEBUG what it decided. Docstrings have `Args:`, `Returns:` and `Raises:`. Branch on enums with `match`/`case`. Hard-code no column name: the defaults come from `ProjectManagementColumnsConfig()`. Pass the tests of K04.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.board.column.column`:\n- `class BoardColumn`:\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def mapping(self, config: HarnessConfig) -> ColumnMapping`:\n    - `HarnessConfig` comes from `hscaffold.model.core.config.harness.config.config`, and `ColumnMapping` from `hscaffold.model.extension.adapter.pm.column.mapping.mapping`.\n    - It reads `config.project_management.columns`, a `ProjectManagementColumnsConfig` of `hscaffold.model.core.config.pm.column.config` whose fields are `backlog`, `ready`, `planned`, `running`, `in_review` and `done`. When that is None it uses `ProjectManagementColumnsConfig()`, whose defaults are \"Backlog\", \"Ready\", \"Planned\", \"Running\", \"In review\" and \"Done\".\n    - It returns `ColumnMapping(backlog=..., ready=..., planned=..., running=..., in_review=..., done=...)`.\n  - `def missing(self, adapter: ProjectToolAdapter, mapping: ColumnMapping, state: TicketState) -> Optional[str]`:\n    - `ProjectToolAdapter` comes from `hscaffold.extension.adapter.pm.tool`, and `TicketState` from `hscaffold.model.extension.adapter.pm.enums`.\n    - It returns `mapping.column_for(state)` when `adapter.check_columns(mapping)` lists `state`, else None.\n    - It lets the `SEProjectToolError` of the adapter (`hscaffold.model.extension.adapter.pm.exception`) propagate, its `Raises:` naming it.\n\nModule `hscaffold.module.board.column.parent.parent`:\n- `class ParentColumn`:\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def state(self, children: Sequence[TicketState]) -> TicketState` applies these rules in order:\n    1. no child gives `BACKLOG`;\n    2. every child `DONE` gives `DONE`;\n    3. one child `PLANNED`, `RUNNING` or `IN_REVIEW`, or at least one `DONE`, gives `RUNNING`;\n    4. one child `READY` gives `READY`;\n    5. anything else gives `BACKLOG`.\n  - Children only in `BACKLOG` and `READY` never give `RUNNING`.\n\nBoth classes store `self.logger = logger if logger else getLogger(__name__)`, log at DEBUG what they decide and never print.",
    "done_when": "`uv run pytest tests/module/board/column -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/board/column` and `uv run mypy src` report nothing.",
    "interface": "Module `hscaffold.module.board.column.column`:\n- `class BoardColumn`:\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def mapping(self, config: HarnessConfig) -> ColumnMapping`:\n    - `HarnessConfig` comes from `hscaffold.model.core.config.harness.config.config`, and `ColumnMapping` from `hscaffold.model.extension.adapter.pm.column.mapping.mapping`.\n    - It reads `config.project_management.columns`, a `ProjectManagementColumnsConfig` of `hscaffold.model.core.config.pm.column.config` whose fields are `backlog`, `ready`, `planned`, `running`, `in_review` and `done`. When that is None it uses `ProjectManagementColumnsConfig()`, whose defaults are \"Backlog\", \"Ready\", \"Planned\", \"Running\", \"In review\" and \"Done\".\n    - It returns `ColumnMapping(backlog=..., ready=..., planned=..., running=..., in_review=..., done=...)`.\n  - `def missing(self, adapter: ProjectToolAdapter, mapping: ColumnMapping, state: TicketState) -> Optional[str]`:\n    - `ProjectToolAdapter` comes from `hscaffold.extension.adapter.pm.tool`, and `TicketState` from `hscaffold.model.extension.adapter.pm.enums`.\n    - It returns `mapping.column_for(state)` when `adapter.check_columns(mapping)` lists `state`, else None.\n    - It lets the `SEProjectToolError` of the adapter (`hscaffold.model.extension.adapter.pm.exception`) propagate, its `Raises:` naming it.\n\nModule `hscaffold.module.board.column.parent.parent`:\n- `class ParentColumn`:\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`\n  - `def state(self, children: Sequence[TicketState]) -> TicketState` applies these rules in order:\n    1. no child gives `BACKLOG`;\n    2. every child `DONE` gives `DONE`;\n    3. one child `PLANNED`, `RUNNING` or `IN_REVIEW`, or at least one `DONE`, gives `RUNNING`;\n    4. one child `READY` gives `READY`;\n    5. anything else gives `BACKLOG`.\n  - Children only in `BACKLOG` and `READY` never give `RUNNING`.\n\nBoth classes store `self.logger = logger if logger else getLogger(__name__)`, log at DEBUG what they decide and never print.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Build the untracked cache file and the move errors",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/board/move/__init__.py",
      "src/hscaffold/module/board/move/exception/__init__.py",
      "src/hscaffold/module/board/move/exception/board_move_errors.py",
      "src/hscaffold/module/board/move/cache/__init__.py",
      "src/hscaffold/module/board/move/cache/cache.py"
    ],
    "brief": "Build the error family of the move module and `BoardCacheFile`, which reads and writes the untracked board cache in the Git folder. BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) and E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md, Proposed path `.git/hscaffold/board-items.json`) apply. A missing or damaged cache is rebuilt (UC-F6-02 error flow 5a, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md). The bytes are the same on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).\n\nFollow AGENT.md:\n- the error family shares `board_move_errors.py`, re-exported in a sorted `__all__`;\n- open files with `encoding=\"utf-8\"`;\n- log at ERROR just before each `raise`, keeping the cause with `from error`;\n- never log or quote the content of the cache, only its path and the error type.\n\nFind the Git folder as `ClaimFile` of `src/hscaffold/module/board/claim/file/file.py` does, and read that file for the shape. Pass the tests of K06.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.board.move.exception` re-exports, in a sorted `__all__`, the classes of `board_move_errors.py`:\n- `SEBoardMoveError(SEBoardError)`. `SEBoardError` comes from `hscaffold.module.board.exception`, and the class inherits its `EXIT_CODE`, `ExitCode.FAILURE`.\n- `SEBoardMoveCacheUnwritable(SEBoardMoveError)`.\nBoth are built with `(cause: str, action: str)`.\n\nModule `hscaffold.module.board.move.cache.cache`:\n- `class BoardCacheFile`:\n  - `FOLDER: ClassVar[str] = \"hscaffold\"`\n  - `NAME: ClassVar[str] = \"board-items.json\"`\n  - `GIT_DIR_PREFIX: ClassVar[str] = \"gitdir:\"`\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`\n  - `def path(self) -> Path` returns `<git-dir>/hscaffold/board-items.json`. The Git folder is `root/.git` when that is a folder, else the folder its `gitdir:` line names, a relative one resolved against the root (as `ClaimFile` of `hscaffold.module.board.claim.file.file` finds it).\n  - `def read(self) -> BoardCache` never raises:\n    - a missing file gives `BoardCache()`;\n    - a file that cannot be read (`OSError`), is not JSON (`ValueError`) or does not validate (`SEInvalidModelException` of `hscaffold.core.exception.base_exceptions`, or pydantic's `ValidationError`) logs a WARNING with the type of the error only, and gives `BoardCache()`: the cache is rebuilt.\n  - `def write(self, cache: BoardCache) -> None` creates the folder and writes `json.dumps(cache.model_dump(mode=\"json\", by_alias=True), indent=2, sort_keys=True) + \"\\n\"`, in UTF-8 with LF line ends only (`newline=\"\\n\"`), so the bytes are the same on every system. An `OSError` is logged at ERROR, then raised as `SEBoardMoveCacheUnwritable`, whose cause names the path and never the content, chained `from error`.\n\nUsed from another task of this plan: `BoardCache` of `hscaffold.model.module.board.cache.cache`, with its fields `entries: List[CacheEntry]` and `pending: List[PendingMove]`, kebab-case keys (`roadmap-id`, `column`, `closed`, `state`).",
    "done_when": "`uv run pytest tests/module/board/move/cache tests/module/board/move/exception -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/board/move` and `uv run mypy src` report nothing.",
    "interface": "Module `hscaffold.module.board.move.exception` re-exports, in a sorted `__all__`, the classes of `board_move_errors.py`:\n- `SEBoardMoveError(SEBoardError)`. `SEBoardError` comes from `hscaffold.module.board.exception`, and the class inherits its `EXIT_CODE`, `ExitCode.FAILURE`.\n- `SEBoardMoveCacheUnwritable(SEBoardMoveError)`.\nBoth are built with `(cause: str, action: str)`.\n\nModule `hscaffold.module.board.move.cache.cache`:\n- `class BoardCacheFile`:\n  - `FOLDER: ClassVar[str] = \"hscaffold\"`\n  - `NAME: ClassVar[str] = \"board-items.json\"`\n  - `GIT_DIR_PREFIX: ClassVar[str] = \"gitdir:\"`\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`\n  - `def path(self) -> Path` returns `<git-dir>/hscaffold/board-items.json`. The Git folder is `root/.git` when that is a folder, else the folder its `gitdir:` line names, a relative one resolved against the root (as `ClaimFile` of `hscaffold.module.board.claim.file.file` finds it).\n  - `def read(self) -> BoardCache` never raises:\n    - a missing file gives `BoardCache()`;\n    - a file that cannot be read (`OSError`), is not JSON (`ValueError`) or does not validate (`SEInvalidModelException` of `hscaffold.core.exception.base_exceptions`, or pydantic's `ValidationError`) logs a WARNING with the type of the error only, and gives `BoardCache()`: the cache is rebuilt.\n  - `def write(self, cache: BoardCache) -> None` creates the folder and writes `json.dumps(cache.model_dump(mode=\"json\", by_alias=True), indent=2, sort_keys=True) + \"\\n\"`, in UTF-8 with LF line ends only (`newline=\"\\n\"`), so the bytes are the same on every system. An `OSError` is logged at ERROR, then raised as `SEBoardMoveCacheUnwritable`, whose cause names the path and never the content, chained `from error`.\n\nUsed from another task of this plan: `BoardCache` of `hscaffold.model.module.board.cache.cache`, with its fields `entries: List[CacheEntry]` and `pending: List[PendingMove]`, kebab-case keys (`roadmap-id`, `column`, `closed`, `state`).",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Configuration docs: project-management.columns and board.close-done",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md",
      "docs/technical/configuration.md"
    ],
    "brief": "Document the two new optional sections of `harness.yaml`.\n\n- `project-management.columns`: one tool column per state, under the keys `backlog`, `ready`, `planned`, `running`, `in-review` and `done`. Its defaults are Backlog, Ready, Planned, Running, In review and Done when it is absent. Two states may share one column, and an unknown state is refused. REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md) and BR-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) apply.\n- `board.close-done`: `true` by default, closes the items of what is done (UC-F6-02, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md).\n\nIn `docs/technical/configuration.md`, add both to the Example and to the `project-management` section, and add a `board` section among the top-level keys, with the rule of each key and its default. Keep the page's existing order and shape.\n\nIn `src/hscaffold/model/core/config/README.md`, add `ProjectManagementColumnsConfig` (`pm/column/`) and `BoardConfig` (`board/`) to the prose, to the table of sections and to the Mermaid diagram, in the shape of the `readme` skill (`.claude/skills/readme/`).\n\nDo not draw or touch `.graphify/` (TKT-29). Write British English with no em dash. The specification pages are read-only.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing, and `docs/technical/configuration.md` documents `project-management.columns` and `board.close-done` with their defaults.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "README of the board models: the cache and the move enums",
    "agent": "doc-writer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/model/module/board/README.md"
    ],
    "brief": "Update `src/hscaffold/model/module/board/README.md` for the new folders.\n\n- `cache/`: `BoardCache`, `CacheEntry` and `PendingMove`, the untracked cache of each item's column and closed flag and of the pending moves. The cache lives in `<git-dir>/hscaffold/board-items.json`, never in the working tree. E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) and BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) apply.\n- `move/enums.py`: `BoardMoveOutcome` and `TicketStep` (UC-F6-02, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md).\n\nExplain in prose how the tracked board file (`.hscaffold/board.json`, `BoardRegister`) and the untracked cache split the fields of a board item. Add the new models to the Mermaid diagram, in the shape of the `readme` skill (`.claude/skills/readme/`). Do not draw or touch `.graphify/` (TKT-29). Write British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Build the pending replay, the parent moves and the closing",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/board/move/replay/__init__.py",
      "src/hscaffold/module/board/move/replay/replay.py",
      "src/hscaffold/module/board/move/parent/__init__.py",
      "src/hscaffold/module/board/move/parent/parent.py",
      "src/hscaffold/module/board/move/closing/__init__.py",
      "src/hscaffold/module/board/move/closing/closing.py"
    ],
    "brief": "Build three parts of the move module.\n\n- `PendingReplay` replays the moves the cache kept pending while the tool was down (UC-F6-02 error flows 4a and 4b, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md; FL-F6-01 Errors, docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md).\n- `ParentMove` moves the epic and the phase when the column their children give changes (UC-F6-02 main flow step 6; E-F6-01 Lifecycle, docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md; BR-F6-06, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md).\n- `BoardClosing`, on Done, closes the ticket's item, then each epic and phase whose items are all closed, then the milestone left with none open (UC-F6-02 main flow step 7 and error flow 7a; FL-F6-01 step 6; `close_item` and `close_milestone` of docs/technical/interfaces/pm-tool.md).\n\nNone of them raises, writes a tracked file or touches an assignee (BR-F6-02, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md). Only the console lines the interface pins are printed. Recompute the waiting tickets of BR-F6-07 nowhere: they belong to T6.14.\n\nFollow AGENT.md: the logger is taken last and stored; WARNING for a failure the code recovers from; lazy log arguments; `match`/`case` on enums; catch `SEProjectToolError` (`hscaffold.model.extension.adapter.pm.exception`), never a bare `Exception`; no credential logged. `src/` never passes a logger when it builds a class (`ParentColumn()`). Pass the tests of K05 for these three classes: `tests/module/board/move/replay`, `parent` and `closing`.\n\nInterface (the tests and the code meet on it): Pinned for this task and for the code it tests.\n\nModule `hscaffold.module.board.move.replay.replay`:\n- `class PendingReplay`:\n  - `def __init__(self, adapter: ProjectToolAdapter, logger: Optional[Logger] = None) -> None`\n  - `def replay(self, cache: BoardCache, register: BoardRegister, skip: str) -> BoardCache` takes each move of `cache.pending` in order, except the one whose `roadmap_id == skip`:\n    - when `register.find(id)` has a `tool_id`, it calls `adapter.move_item(tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved(id, state)`. An `SEProjectToolError` keeps the move pending, logs a WARNING and prints nothing.\n    - a record that is missing or has no `tool_id` drops the move, with a WARNING.\n    - It returns the new cache and never raises.\n\nModule `hscaffold.module.board.move.parent.parent`:\n- `class ParentMove`:\n  - `LINE: ClassVar[str] = \"The move of {item} to {state} is pending: {cause}\"`\n  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n  - `def follow(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache`:\n    - The epic is `register.find(record.parent)`. Its state is `ParentColumn().state(...)` over `cache.state_of(ticket) or TicketState.BACKLOG` for every ticket record whose `parent` is the epic, in register order.\n    - Then the phase is `register.find(epic.parent)`. Its state comes from its epics: the computed state for this epic, and the cache state (or BACKLOG) for the others.\n    - A parent whose computed state differs from `cache.state_of(parent)` is moved with `adapter.move_item(parent.tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved`. An `SEProjectToolError` gives `cache.queued(parent id, state)` and one WARNING line (`LINE`, `LineKind.WARNING`).\n    - A parent that is missing or has no `tool_id` is skipped, with a DEBUG log.\n    - It never raises.\n\nModule `hscaffold.module.board.move.closing.closing`:\n- `class BoardClosing`:\n  - `LINE: ClassVar[str] = \"{item} cannot be closed: {cause} It stays Done.\"`\n  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n  - `def close(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache` closes in this order:\n    1. `adapter.close_item(record.tool_id)`, then `cache.closed_item(record.roadmap_id)`;\n    2. the epic, once every ticket whose `parent` is the epic is closed in the cache (`close_item`, then `closed_item`);\n    3. the phase, once every epic whose `parent` is the phase is closed;\n    4. once the phase is closed, its `milestone`, with `adapter.close_milestone(milestone)`, when `PmCapability.MILESTONES` is in `adapter.CAPABILITIES`.\n  - An item already closed in the cache is not closed again.\n  - A `Degradation` or an `SEProjectToolError` stops the closing. It prints one WARNING line (`LINE`), and the item stays Done and open in the cache (UC-F6-02 7a). It never raises.\n\nModule `hscaffold.module.board.move.move`:\n- `class BoardMove(BoardFlow)`. `BoardFlow` comes from `hscaffold.module.board.flow` and gives `root`, `console` and `harness()`, which raises `SEBoardConfigRefused` and `SEBoardModuleOff`.\n  - The line templates:\n    - `NO_ITEM_LINE: ClassVar[str] = \"No move of {ticket}: it has no item on the board. Create it with hscaffold board create.\"`\n    - `COLUMN_LINE: ClassVar[str] = \"No move of {ticket} to {state}: the column {column!r} is not on {adapter}. Check project-management.columns in harness.yaml.\"`\n    - `PENDING_LINE: ClassVar[str] = \"The move of {ticket} to {state} is pending: {cause} The next move replays it.\"`\n    - `CREDENTIAL_LINE: ClassVar[str] = \"The move of {ticket} to {state} is pending: {adapter} refused the credential. Set it with hscaffold credentials set.\"`\n    - `DEGRADED_LINE: ClassVar[str] = \"{operation}: {reason} Instead: {instead}\"`\n    - `CACHE_LINE: ClassVar[str] = \"The board cache was not written: {cause}\"`\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, board_file: Optional[BoardFile] = None, cache_file: Optional[BoardCacheFile] = None, logger: Optional[Logger] = None) -> None`. `BoardFile` comes from `hscaffold.module.board.board.file.file`. Defaults: `BoardFile(root)`, `BoardCacheFile(root)`, and the adapter built at the first move.\n  - `def state_of(self, step: TicketStep) -> TicketState`, with `match`: PLAN_WRITTEN gives PLANNED, RUN_STARTED gives RUNNING, PULL_REQUEST_OPEN gives IN_REVIEW and MERGED gives DONE.\n  - `def step(self, ticket_id: str, step: TicketStep) -> BoardMoveOutcome` returns `self.move(ticket_id, self.state_of(step))`.\n  - `def move(self, ticket_id: str, state: TicketState) -> BoardMoveOutcome` never raises. It goes through these steps:\n    1. `self.harness()`: `SEBoardModuleOff` gives OFF, with nothing printed. `SEBoardConfigRefused` gives OFF and one WARNING line with its cause.\n    2. `config.project_management.tool` is `ProjectManagementTool.NONE` (a `match`): it returns NO_TOOL, prints nothing and writes no file.\n    3. `mapping = BoardColumn().mapping(config)`. When no adapter was given, `adapter = AdapterLookup().project_tool(config, mapping)` (`hscaffold.extension.adapter.lookup.lookup`).\n    4. `register = board_file.read()`: an `SEBoardCreationFileInvalid` (`hscaffold.module.board.board.exception`), a missing record or a record without `tool_id` gives NO_ITEM and one WARNING line (`NO_ITEM_LINE`).\n    5. `cache = cache_file.read()`, then `cache = PendingReplay(adapter).replay(cache, register, skip=ticket_id)`.\n    6. When `cache.state_of(ticket_id) == state` and no move of the ticket is pending, it returns UNCHANGED: no call for the ticket, and the cache is written.\n    7. When `BoardColumn().missing(adapter, mapping, state)` is not None, it returns COLUMN_MISSING with one WARNING line (`COLUMN_LINE`, naming `state.value` and the column). No move is made and nothing is queued.\n    8. `adapter.move_item(record.tool_id, state)`:\n       - a `BoardItem` gives MOVED and `cache.moved`;\n       - a `Degradation` gives DEGRADED, one WARNING line (`DEGRADED_LINE`) and `cache.moved`;\n       - an `SEProjectToolColumnError` gives COLUMN_MISSING (`COLUMN_LINE`);\n       - an `SEProjectToolUnauthorizedError` gives PENDING, one line (`CREDENTIAL_LINE`) and `cache.queued`;\n       - any other `SEProjectToolError` from `check_columns` or `move_item` (unreachable, refused, transition, rate-limited) gives PENDING, one line (`PENDING_LINE`, with `error.cause`) and `cache.queued`.\n    9. After MOVED or DEGRADED, `cache = ParentMove(adapter, self.console).follow(cache, register, record)`. When `state` is DONE and `config.board` is None or `config.board.close_done` is true, `cache = BoardClosing(adapter, self.console).close(cache, register, record)`.\n    10. `cache_file.write(cache)`: an `SEBoardMoveCacheUnwritable` gives one WARNING line (`CACHE_LINE`), and the outcome is kept.\n  - It prints exactly one line for a failed move of the ticket. It reads the tracked board file and never writes it. It never calls `assign` or `unassign`, and logs no credential.\n\nUsed by these classes and built by other tasks of this plan:\n- `BoardCache` (`hscaffold.model.module.board.cache.cache`): `entries`, `pending`, `find(roadmap_id) -> Optional[CacheEntry]`, `state_of(roadmap_id) -> Optional[TicketState]`, `is_closed(roadmap_id) -> bool`, `moved(roadmap_id, state) -> BoardCache`, `closed_item(roadmap_id) -> BoardCache` and `queued(roadmap_id, state) -> BoardCache`.\n- `PendingMove(roadmap_id: str, state: TicketState)` (`hscaffold.model.module.board.cache.pending.pending`).\n- `BoardMoveOutcome` and `TicketStep` (`hscaffold.model.module.board.move.enums`), with the values `column-missing`, `degraded`, `moved`, `no-item`, `no-tool`, `off`, `pending` and `unchanged`, and `merged`, `plan-written`, `pull-request-open` and `run-started`.\n- `BoardColumn().mapping(config) -> ColumnMapping` and `BoardColumn().missing(adapter, mapping, state) -> Optional[str]` (`hscaffold.module.board.column.column`).\n- `ParentColumn().state(children) -> TicketState` (`hscaffold.module.board.column.parent.parent`).\n- `BoardCacheFile(root)` (`hscaffold.module.board.move.cache.cache`), with `path() -> Path` (`<git-dir>/hscaffold/board-items.json`), `read() -> BoardCache` (never raises) and `write(cache) -> None`, which raises `SEBoardMoveCacheUnwritable` (`hscaffold.module.board.move.exception`).\n- From the prerequisites: `BoardRecord` and `BoardRegister` (T6.01, `find(roadmap_id)`), and `ProjectToolAdapter.move_item`, `check_columns`, `close_item`, `close_milestone` and `CAPABILITIES`.\n\nTest helper `tests/module/board/move/stand_in_tool.py`:\n- `class StandInTool(ProjectToolAdapter)`:\n  - `ID: ClassVar[str] = \"stand-in\"`, `DISPLAY_NAME: ClassVar[str] = \"Stand-in\"`, `CAPABILITIES = frozenset({PmCapability.TRANSITIONS, PmCapability.MILESTONES, PmCapability.ASSIGNEES})`\n  - `def __init__(self, mapping: Optional[ColumnMapping] = None) -> None`\n  - Attributes:\n    - `items: Dict[str, BoardItem]`, by tool id;\n    - `calls: List[str]`, one entry per write: `\"move <tool id> <state value>\"`, `\"close <tool id>\"` or `\"close-milestone <name>\"`;\n    - `unreachable: bool = False`: every operation raises `SEProjectToolUnreachableError(self.ID, operation, \"The tool cannot be reached.\", \"Try again later.\")`;\n    - `unauthorized: bool = False`: `check_columns` and `move_item` raise `SEProjectToolUnauthorizedError`;\n    - `missing: List[TicketState] = []`, returned by `check_columns`;\n    - `refuse_close: bool = False`: `close_item` raises `SEProjectToolRefusedError`;\n    - `degrade_moves: bool = False`: `move_item` returns a `Degradation`.\n  - `move_item` keeps the item's `assignee` and returns the item with `column=state`. `close_item` sets `closed`. The other operations return minimal values.\n  - A stand-in per adapter is `type(\"StandInOfAdapter\", (StandInTool,), {\"ID\": adapter_id, \"DISPLAY_NAME\": adapter_id})()`.\n\nFixtures in `tests/module/board/move/conftest.py`:\n- `ADAPTER_IDS = [\"github-projects\", \"jira\", \"gitlab\", \"linear\", \"notion\", \"shortcut\", \"trello\"]`\n- `adapter_id`, parametrised over `ADAPTER_IDS`.\n- `make_tool(adapter_id)`: a `StandInTool` holding the items `P1`, `E1.1`, `E1.2`, `T1.01` and `T1.02` (parent `E1.1`) and `T1.03` (parent `E1.2`), with tool ids `#1` to `#6`. `T1.01` is assigned to a `ToolAccount` (`hscaffold.model.extension.adapter.pm.tool.account.account`), and the phase has the milestone `P1`.\n- `make_root(folder, tool, columns=None, board=True)`: a Git repository (`git init`, a local user name and email, one commit) holding `harness.yaml` (`project-management.tool` set to `tool`, an optional `columns` mapping, `modules.board` set to `board`) and `.hscaffold/board.json`, the `BoardRegister` of the same records written with `BoardFile`. Everything is committed, so `git status --porcelain` prints nothing.\n- `root`, built from `tmp_path` and `adapter_id`; `tool`; and `console`, a `TerminalConsole()`.",
    "done_when": "`uv run pytest tests/module/board/move/replay tests/module/board/move/parent tests/module/board/move/closing -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/board/move` and `uv run mypy src` report nothing.",
    "interface": "Pinned for this task and for the code it tests.\n\nModule `hscaffold.module.board.move.replay.replay`:\n- `class PendingReplay`:\n  - `def __init__(self, adapter: ProjectToolAdapter, logger: Optional[Logger] = None) -> None`\n  - `def replay(self, cache: BoardCache, register: BoardRegister, skip: str) -> BoardCache` takes each move of `cache.pending` in order, except the one whose `roadmap_id == skip`:\n    - when `register.find(id)` has a `tool_id`, it calls `adapter.move_item(tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved(id, state)`. An `SEProjectToolError` keeps the move pending, logs a WARNING and prints nothing.\n    - a record that is missing or has no `tool_id` drops the move, with a WARNING.\n    - It returns the new cache and never raises.\n\nModule `hscaffold.module.board.move.parent.parent`:\n- `class ParentMove`:\n  - `LINE: ClassVar[str] = \"The move of {item} to {state} is pending: {cause}\"`\n  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n  - `def follow(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache`:\n    - The epic is `register.find(record.parent)`. Its state is `ParentColumn().state(...)` over `cache.state_of(ticket) or TicketState.BACKLOG` for every ticket record whose `parent` is the epic, in register order.\n    - Then the phase is `register.find(epic.parent)`. Its state comes from its epics: the computed state for this epic, and the cache state (or BACKLOG) for the others.\n    - A parent whose computed state differs from `cache.state_of(parent)` is moved with `adapter.move_item(parent.tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved`. An `SEProjectToolError` gives `cache.queued(parent id, state)` and one WARNING line (`LINE`, `LineKind.WARNING`).\n    - A parent that is missing or has no `tool_id` is skipped, with a DEBUG log.\n    - It never raises.\n\nModule `hscaffold.module.board.move.closing.closing`:\n- `class BoardClosing`:\n  - `LINE: ClassVar[str] = \"{item} cannot be closed: {cause} It stays Done.\"`\n  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n  - `def close(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache` closes in this order:\n    1. `adapter.close_item(record.tool_id)`, then `cache.closed_item(record.roadmap_id)`;\n    2. the epic, once every ticket whose `parent` is the epic is closed in the cache (`close_item`, then `closed_item`);\n    3. the phase, once every epic whose `parent` is the phase is closed;\n    4. once the phase is closed, its `milestone`, with `adapter.close_milestone(milestone)`, when `PmCapability.MILESTONES` is in `adapter.CAPABILITIES`.\n  - An item already closed in the cache is not closed again.\n  - A `Degradation` or an `SEProjectToolError` stops the closing. It prints one WARNING line (`LINE`), and the item stays Done and open in the cache (UC-F6-02 7a). It never raises.\n\nModule `hscaffold.module.board.move.move`:\n- `class BoardMove(BoardFlow)`. `BoardFlow` comes from `hscaffold.module.board.flow` and gives `root`, `console` and `harness()`, which raises `SEBoardConfigRefused` and `SEBoardModuleOff`.\n  - The line templates:\n    - `NO_ITEM_LINE: ClassVar[str] = \"No move of {ticket}: it has no item on the board. Create it with hscaffold board create.\"`\n    - `COLUMN_LINE: ClassVar[str] = \"No move of {ticket} to {state}: the column {column!r} is not on {adapter}. Check project-management.columns in harness.yaml.\"`\n    - `PENDING_LINE: ClassVar[str] = \"The move of {ticket} to {state} is pending: {cause} The next move replays it.\"`\n    - `CREDENTIAL_LINE: ClassVar[str] = \"The move of {ticket} to {state} is pending: {adapter} refused the credential. Set it with hscaffold credentials set.\"`\n    - `DEGRADED_LINE: ClassVar[str] = \"{operation}: {reason} Instead: {instead}\"`\n    - `CACHE_LINE: ClassVar[str] = \"The board cache was not written: {cause}\"`\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, board_file: Optional[BoardFile] = None, cache_file: Optional[BoardCacheFile] = None, logger: Optional[Logger] = None) -> None`. `BoardFile` comes from `hscaffold.module.board.board.file.file`. Defaults: `BoardFile(root)`, `BoardCacheFile(root)`, and the adapter built at the first move.\n  - `def state_of(self, step: TicketStep) -> TicketState`, with `match`: PLAN_WRITTEN gives PLANNED, RUN_STARTED gives RUNNING, PULL_REQUEST_OPEN gives IN_REVIEW and MERGED gives DONE.\n  - `def step(self, ticket_id: str, step: TicketStep) -> BoardMoveOutcome` returns `self.move(ticket_id, self.state_of(step))`.\n  - `def move(self, ticket_id: str, state: TicketState) -> BoardMoveOutcome` never raises. It goes through these steps:\n    1. `self.harness()`: `SEBoardModuleOff` gives OFF, with nothing printed. `SEBoardConfigRefused` gives OFF and one WARNING line with its cause.\n    2. `config.project_management.tool` is `ProjectManagementTool.NONE` (a `match`): it returns NO_TOOL, prints nothing and writes no file.\n    3. `mapping = BoardColumn().mapping(config)`. When no adapter was given, `adapter = AdapterLookup().project_tool(config, mapping)` (`hscaffold.extension.adapter.lookup.lookup`).\n    4. `register = board_file.read()`: an `SEBoardCreationFileInvalid` (`hscaffold.module.board.board.exception`), a missing record or a record without `tool_id` gives NO_ITEM and one WARNING line (`NO_ITEM_LINE`).\n    5. `cache = cache_file.read()`, then `cache = PendingReplay(adapter).replay(cache, register, skip=ticket_id)`.\n    6. When `cache.state_of(ticket_id) == state` and no move of the ticket is pending, it returns UNCHANGED: no call for the ticket, and the cache is written.\n    7. When `BoardColumn().missing(adapter, mapping, state)` is not None, it returns COLUMN_MISSING with one WARNING line (`COLUMN_LINE`, naming `state.value` and the column). No move is made and nothing is queued.\n    8. `adapter.move_item(record.tool_id, state)`:\n       - a `BoardItem` gives MOVED and `cache.moved`;\n       - a `Degradation` gives DEGRADED, one WARNING line (`DEGRADED_LINE`) and `cache.moved`;\n       - an `SEProjectToolColumnError` gives COLUMN_MISSING (`COLUMN_LINE`);\n       - an `SEProjectToolUnauthorizedError` gives PENDING, one line (`CREDENTIAL_LINE`) and `cache.queued`;\n       - any other `SEProjectToolError` from `check_columns` or `move_item` (unreachable, refused, transition, rate-limited) gives PENDING, one line (`PENDING_LINE`, with `error.cause`) and `cache.queued`.\n    9. After MOVED or DEGRADED, `cache = ParentMove(adapter, self.console).follow(cache, register, record)`. When `state` is DONE and `config.board` is None or `config.board.close_done` is true, `cache = BoardClosing(adapter, self.console).close(cache, register, record)`.\n    10. `cache_file.write(cache)`: an `SEBoardMoveCacheUnwritable` gives one WARNING line (`CACHE_LINE`), and the outcome is kept.\n  - It prints exactly one line for a failed move of the ticket. It reads the tracked board file and never writes it. It never calls `assign` or `unassign`, and logs no credential.\n\nUsed by these classes and built by other tasks of this plan:\n- `BoardCache` (`hscaffold.model.module.board.cache.cache`): `entries`, `pending`, `find(roadmap_id) -> Optional[CacheEntry]`, `state_of(roadmap_id) -> Optional[TicketState]`, `is_closed(roadmap_id) -> bool`, `moved(roadmap_id, state) -> BoardCache`, `closed_item(roadmap_id) -> BoardCache` and `queued(roadmap_id, state) -> BoardCache`.\n- `PendingMove(roadmap_id: str, state: TicketState)` (`hscaffold.model.module.board.cache.pending.pending`).\n- `BoardMoveOutcome` and `TicketStep` (`hscaffold.model.module.board.move.enums`), with the values `column-missing`, `degraded`, `moved`, `no-item`, `no-tool`, `off`, `pending` and `unchanged`, and `merged`, `plan-written`, `pull-request-open` and `run-started`.\n- `BoardColumn().mapping(config) -> ColumnMapping` and `BoardColumn().missing(adapter, mapping, state) -> Optional[str]` (`hscaffold.module.board.column.column`).\n- `ParentColumn().state(children) -> TicketState` (`hscaffold.module.board.column.parent.parent`).\n- `BoardCacheFile(root)` (`hscaffold.module.board.move.cache.cache`), with `path() -> Path` (`<git-dir>/hscaffold/board-items.json`), `read() -> BoardCache` (never raises) and `write(cache) -> None`, which raises `SEBoardMoveCacheUnwritable` (`hscaffold.module.board.move.exception`).\n- From the prerequisites: `BoardRecord` and `BoardRegister` (T6.01, `find(roadmap_id)`), and `ProjectToolAdapter.move_item`, `check_columns`, `close_item`, `close_milestone` and `CAPABILITIES`.\n\nTest helper `tests/module/board/move/stand_in_tool.py`:\n- `class StandInTool(ProjectToolAdapter)`:\n  - `ID: ClassVar[str] = \"stand-in\"`, `DISPLAY_NAME: ClassVar[str] = \"Stand-in\"`, `CAPABILITIES = frozenset({PmCapability.TRANSITIONS, PmCapability.MILESTONES, PmCapability.ASSIGNEES})`\n  - `def __init__(self, mapping: Optional[ColumnMapping] = None) -> None`\n  - Attributes:\n    - `items: Dict[str, BoardItem]`, by tool id;\n    - `calls: List[str]`, one entry per write: `\"move <tool id> <state value>\"`, `\"close <tool id>\"` or `\"close-milestone <name>\"`;\n    - `unreachable: bool = False`: every operation raises `SEProjectToolUnreachableError(self.ID, operation, \"The tool cannot be reached.\", \"Try again later.\")`;\n    - `unauthorized: bool = False`: `check_columns` and `move_item` raise `SEProjectToolUnauthorizedError`;\n    - `missing: List[TicketState] = []`, returned by `check_columns`;\n    - `refuse_close: bool = False`: `close_item` raises `SEProjectToolRefusedError`;\n    - `degrade_moves: bool = False`: `move_item` returns a `Degradation`.\n  - `move_item` keeps the item's `assignee` and returns the item with `column=state`. `close_item` sets `closed`. The other operations return minimal values.\n  - A stand-in per adapter is `type(\"StandInOfAdapter\", (StandInTool,), {\"ID\": adapter_id, \"DISPLAY_NAME\": adapter_id})()`.\n\nFixtures in `tests/module/board/move/conftest.py`:\n- `ADAPTER_IDS = [\"github-projects\", \"jira\", \"gitlab\", \"linear\", \"notion\", \"shortcut\", \"trello\"]`\n- `adapter_id`, parametrised over `ADAPTER_IDS`.\n- `make_tool(adapter_id)`: a `StandInTool` holding the items `P1`, `E1.1`, `E1.2`, `T1.01` and `T1.02` (parent `E1.1`) and `T1.03` (parent `E1.2`), with tool ids `#1` to `#6`. `T1.01` is assigned to a `ToolAccount` (`hscaffold.model.extension.adapter.pm.tool.account.account`), and the phase has the milestone `P1`.\n- `make_root(folder, tool, columns=None, board=True)`: a Git repository (`git init`, a local user name and email, one commit) holding `harness.yaml` (`project-management.tool` set to `tool`, an optional `columns` mapping, `modules.board` set to `board`) and `.hscaffold/board.json`, the `BoardRegister` of the same records written with `BoardFile`. Everything is committed, so `git status --porcelain` prints nothing.\n- `root`, built from `tmp_path` and `adapter_id`; `tool`; and `console`, a `TerminalConsole()`.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "Build BoardMove, the one call each ticket command makes",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K08",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/board/move/move.py"
    ],
    "brief": "Build `BoardMove` in `src/hscaffold/module/board/move/move.py`. It names the ticket's new state from the step a ticket command reached and finds the tool's own column. The adapter's `move_item` moves the item, the local cache records the column, the epic and the phase follow, and on Done the items are closed. These come from UC-F6-02 main flow steps 1 to 7 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), FL-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md) and REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md).\n\nThe rules it keeps:\n- A move never changes a tracked file (BR-F6-02, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md).\n- The mapping is the same for every adapter (BR-F6-06, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md).\n- A tool that is down, or a credential that expired, delays the move and never stops a run. The move is reported once and kept pending (error flows 4a and 4b).\n- A missing column means no move, with a message naming the state and the column (4c).\n- No tool means no move and no error (alternative flow A4).\n- The assignee is kept (A3, `move_item` of docs/technical/interfaces/pm-tool.md).\n- No credential is logged (docs/specs/05-non-functional/security.md).\n\nWiring `BoardMove.step` into the plan, run and finish commands is not part of this task: see the assumptions of the plan. Write the docstring's `Notes:` so that a ticket command needs only `BoardMove(root, console).step(ticket_id, TicketStep.<STEP>)`.\n\nFollow AGENT.md: the class subclasses `BoardFlow`; the logger is taken last and stored; `match`/`case` on `TicketStep` and `ProjectManagementTool`; the specific `SEProjectToolError` subclasses (`hscaffold.model.extension.adapter.pm.exception`) are caught, never a bare `Exception`; one sentence per message line; lazy logging; the async methods after the sync ones (there are none). Pass the tests of K05 in `tests/module/board/move/move/`.\n\nInterface (the tests and the code meet on it): Pinned for this task and for the code it tests.\n\nModule `hscaffold.module.board.move.replay.replay`:\n- `class PendingReplay`:\n  - `def __init__(self, adapter: ProjectToolAdapter, logger: Optional[Logger] = None) -> None`\n  - `def replay(self, cache: BoardCache, register: BoardRegister, skip: str) -> BoardCache` takes each move of `cache.pending` in order, except the one whose `roadmap_id == skip`:\n    - when `register.find(id)` has a `tool_id`, it calls `adapter.move_item(tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved(id, state)`. An `SEProjectToolError` keeps the move pending, logs a WARNING and prints nothing.\n    - a record that is missing or has no `tool_id` drops the move, with a WARNING.\n    - It returns the new cache and never raises.\n\nModule `hscaffold.module.board.move.parent.parent`:\n- `class ParentMove`:\n  - `LINE: ClassVar[str] = \"The move of {item} to {state} is pending: {cause}\"`\n  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n  - `def follow(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache`:\n    - The epic is `register.find(record.parent)`. Its state is `ParentColumn().state(...)` over `cache.state_of(ticket) or TicketState.BACKLOG` for every ticket record whose `parent` is the epic, in register order.\n    - Then the phase is `register.find(epic.parent)`. Its state comes from its epics: the computed state for this epic, and the cache state (or BACKLOG) for the others.\n    - A parent whose computed state differs from `cache.state_of(parent)` is moved with `adapter.move_item(parent.tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved`. An `SEProjectToolError` gives `cache.queued(parent id, state)` and one WARNING line (`LINE`, `LineKind.WARNING`).\n    - A parent that is missing or has no `tool_id` is skipped, with a DEBUG log.\n    - It never raises.\n\nModule `hscaffold.module.board.move.closing.closing`:\n- `class BoardClosing`:\n  - `LINE: ClassVar[str] = \"{item} cannot be closed: {cause} It stays Done.\"`\n  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n  - `def close(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache` closes in this order:\n    1. `adapter.close_item(record.tool_id)`, then `cache.closed_item(record.roadmap_id)`;\n    2. the epic, once every ticket whose `parent` is the epic is closed in the cache (`close_item`, then `closed_item`);\n    3. the phase, once every epic whose `parent` is the phase is closed;\n    4. once the phase is closed, its `milestone`, with `adapter.close_milestone(milestone)`, when `PmCapability.MILESTONES` is in `adapter.CAPABILITIES`.\n  - An item already closed in the cache is not closed again.\n  - A `Degradation` or an `SEProjectToolError` stops the closing. It prints one WARNING line (`LINE`), and the item stays Done and open in the cache (UC-F6-02 7a). It never raises.\n\nModule `hscaffold.module.board.move.move`:\n- `class BoardMove(BoardFlow)`. `BoardFlow` comes from `hscaffold.module.board.flow` and gives `root`, `console` and `harness()`, which raises `SEBoardConfigRefused` and `SEBoardModuleOff`.\n  - The line templates:\n    - `NO_ITEM_LINE: ClassVar[str] = \"No move of {ticket}: it has no item on the board. Create it with hscaffold board create.\"`\n    - `COLUMN_LINE: ClassVar[str] = \"No move of {ticket} to {state}: the column {column!r} is not on {adapter}. Check project-management.columns in harness.yaml.\"`\n    - `PENDING_LINE: ClassVar[str] = \"The move of {ticket} to {state} is pending: {cause} The next move replays it.\"`\n    - `CREDENTIAL_LINE: ClassVar[str] = \"The move of {ticket} to {state} is pending: {adapter} refused the credential. Set it with hscaffold credentials set.\"`\n    - `DEGRADED_LINE: ClassVar[str] = \"{operation}: {reason} Instead: {instead}\"`\n    - `CACHE_LINE: ClassVar[str] = \"The board cache was not written: {cause}\"`\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, board_file: Optional[BoardFile] = None, cache_file: Optional[BoardCacheFile] = None, logger: Optional[Logger] = None) -> None`. `BoardFile` comes from `hscaffold.module.board.board.file.file`. Defaults: `BoardFile(root)`, `BoardCacheFile(root)`, and the adapter built at the first move.\n  - `def state_of(self, step: TicketStep) -> TicketState`, with `match`: PLAN_WRITTEN gives PLANNED, RUN_STARTED gives RUNNING, PULL_REQUEST_OPEN gives IN_REVIEW and MERGED gives DONE.\n  - `def step(self, ticket_id: str, step: TicketStep) -> BoardMoveOutcome` returns `self.move(ticket_id, self.state_of(step))`.\n  - `def move(self, ticket_id: str, state: TicketState) -> BoardMoveOutcome` never raises. It goes through these steps:\n    1. `self.harness()`: `SEBoardModuleOff` gives OFF, with nothing printed. `SEBoardConfigRefused` gives OFF and one WARNING line with its cause.\n    2. `config.project_management.tool` is `ProjectManagementTool.NONE` (a `match`): it returns NO_TOOL, prints nothing and writes no file.\n    3. `mapping = BoardColumn().mapping(config)`. When no adapter was given, `adapter = AdapterLookup().project_tool(config, mapping)` (`hscaffold.extension.adapter.lookup.lookup`).\n    4. `register = board_file.read()`: an `SEBoardCreationFileInvalid` (`hscaffold.module.board.board.exception`), a missing record or a record without `tool_id` gives NO_ITEM and one WARNING line (`NO_ITEM_LINE`).\n    5. `cache = cache_file.read()`, then `cache = PendingReplay(adapter).replay(cache, register, skip=ticket_id)`.\n    6. When `cache.state_of(ticket_id) == state` and no move of the ticket is pending, it returns UNCHANGED: no call for the ticket, and the cache is written.\n    7. When `BoardColumn().missing(adapter, mapping, state)` is not None, it returns COLUMN_MISSING with one WARNING line (`COLUMN_LINE`, naming `state.value` and the column). No move is made and nothing is queued.\n    8. `adapter.move_item(record.tool_id, state)`:\n       - a `BoardItem` gives MOVED and `cache.moved`;\n       - a `Degradation` gives DEGRADED, one WARNING line (`DEGRADED_LINE`) and `cache.moved`;\n       - an `SEProjectToolColumnError` gives COLUMN_MISSING (`COLUMN_LINE`);\n       - an `SEProjectToolUnauthorizedError` gives PENDING, one line (`CREDENTIAL_LINE`) and `cache.queued`;\n       - any other `SEProjectToolError` from `check_columns` or `move_item` (unreachable, refused, transition, rate-limited) gives PENDING, one line (`PENDING_LINE`, with `error.cause`) and `cache.queued`.\n    9. After MOVED or DEGRADED, `cache = ParentMove(adapter, self.console).follow(cache, register, record)`. When `state` is DONE and `config.board` is None or `config.board.close_done` is true, `cache = BoardClosing(adapter, self.console).close(cache, register, record)`.\n    10. `cache_file.write(cache)`: an `SEBoardMoveCacheUnwritable` gives one WARNING line (`CACHE_LINE`), and the outcome is kept.\n  - It prints exactly one line for a failed move of the ticket. It reads the tracked board file and never writes it. It never calls `assign` or `unassign`, and logs no credential.\n\nUsed by these classes and built by other tasks of this plan:\n- `BoardCache` (`hscaffold.model.module.board.cache.cache`): `entries`, `pending`, `find(roadmap_id) -> Optional[CacheEntry]`, `state_of(roadmap_id) -> Optional[TicketState]`, `is_closed(roadmap_id) -> bool`, `moved(roadmap_id, state) -> BoardCache`, `closed_item(roadmap_id) -> BoardCache` and `queued(roadmap_id, state) -> BoardCache`.\n- `PendingMove(roadmap_id: str, state: TicketState)` (`hscaffold.model.module.board.cache.pending.pending`).\n- `BoardMoveOutcome` and `TicketStep` (`hscaffold.model.module.board.move.enums`), with the values `column-missing`, `degraded`, `moved`, `no-item`, `no-tool`, `off`, `pending` and `unchanged`, and `merged`, `plan-written`, `pull-request-open` and `run-started`.\n- `BoardColumn().mapping(config) -> ColumnMapping` and `BoardColumn().missing(adapter, mapping, state) -> Optional[str]` (`hscaffold.module.board.column.column`).\n- `ParentColumn().state(children) -> TicketState` (`hscaffold.module.board.column.parent.parent`).\n- `BoardCacheFile(root)` (`hscaffold.module.board.move.cache.cache`), with `path() -> Path` (`<git-dir>/hscaffold/board-items.json`), `read() -> BoardCache` (never raises) and `write(cache) -> None`, which raises `SEBoardMoveCacheUnwritable` (`hscaffold.module.board.move.exception`).\n- From the prerequisites: `BoardRecord` and `BoardRegister` (T6.01, `find(roadmap_id)`), and `ProjectToolAdapter.move_item`, `check_columns`, `close_item`, `close_milestone` and `CAPABILITIES`.\n\nTest helper `tests/module/board/move/stand_in_tool.py`:\n- `class StandInTool(ProjectToolAdapter)`:\n  - `ID: ClassVar[str] = \"stand-in\"`, `DISPLAY_NAME: ClassVar[str] = \"Stand-in\"`, `CAPABILITIES = frozenset({PmCapability.TRANSITIONS, PmCapability.MILESTONES, PmCapability.ASSIGNEES})`\n  - `def __init__(self, mapping: Optional[ColumnMapping] = None) -> None`\n  - Attributes:\n    - `items: Dict[str, BoardItem]`, by tool id;\n    - `calls: List[str]`, one entry per write: `\"move <tool id> <state value>\"`, `\"close <tool id>\"` or `\"close-milestone <name>\"`;\n    - `unreachable: bool = False`: every operation raises `SEProjectToolUnreachableError(self.ID, operation, \"The tool cannot be reached.\", \"Try again later.\")`;\n    - `unauthorized: bool = False`: `check_columns` and `move_item` raise `SEProjectToolUnauthorizedError`;\n    - `missing: List[TicketState] = []`, returned by `check_columns`;\n    - `refuse_close: bool = False`: `close_item` raises `SEProjectToolRefusedError`;\n    - `degrade_moves: bool = False`: `move_item` returns a `Degradation`.\n  - `move_item` keeps the item's `assignee` and returns the item with `column=state`. `close_item` sets `closed`. The other operations return minimal values.\n  - A stand-in per adapter is `type(\"StandInOfAdapter\", (StandInTool,), {\"ID\": adapter_id, \"DISPLAY_NAME\": adapter_id})()`.\n\nFixtures in `tests/module/board/move/conftest.py`:\n- `ADAPTER_IDS = [\"github-projects\", \"jira\", \"gitlab\", \"linear\", \"notion\", \"shortcut\", \"trello\"]`\n- `adapter_id`, parametrised over `ADAPTER_IDS`.\n- `make_tool(adapter_id)`: a `StandInTool` holding the items `P1`, `E1.1`, `E1.2`, `T1.01` and `T1.02` (parent `E1.1`) and `T1.03` (parent `E1.2`), with tool ids `#1` to `#6`. `T1.01` is assigned to a `ToolAccount` (`hscaffold.model.extension.adapter.pm.tool.account.account`), and the phase has the milestone `P1`.\n- `make_root(folder, tool, columns=None, board=True)`: a Git repository (`git init`, a local user name and email, one commit) holding `harness.yaml` (`project-management.tool` set to `tool`, an optional `columns` mapping, `modules.board` set to `board`) and `.hscaffold/board.json`, the `BoardRegister` of the same records written with `BoardFile`. Everything is committed, so `git status --porcelain` prints nothing.\n- `root`, built from `tmp_path` and `adapter_id`; `tool`; and `console`, a `TerminalConsole()`.",
    "done_when": "`uv run pytest tests/module/board -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/board` and `uv run mypy src` report nothing.",
    "interface": "Pinned for this task and for the code it tests.\n\nModule `hscaffold.module.board.move.replay.replay`:\n- `class PendingReplay`:\n  - `def __init__(self, adapter: ProjectToolAdapter, logger: Optional[Logger] = None) -> None`\n  - `def replay(self, cache: BoardCache, register: BoardRegister, skip: str) -> BoardCache` takes each move of `cache.pending` in order, except the one whose `roadmap_id == skip`:\n    - when `register.find(id)` has a `tool_id`, it calls `adapter.move_item(tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved(id, state)`. An `SEProjectToolError` keeps the move pending, logs a WARNING and prints nothing.\n    - a record that is missing or has no `tool_id` drops the move, with a WARNING.\n    - It returns the new cache and never raises.\n\nModule `hscaffold.module.board.move.parent.parent`:\n- `class ParentMove`:\n  - `LINE: ClassVar[str] = \"The move of {item} to {state} is pending: {cause}\"`\n  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n  - `def follow(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache`:\n    - The epic is `register.find(record.parent)`. Its state is `ParentColumn().state(...)` over `cache.state_of(ticket) or TicketState.BACKLOG` for every ticket record whose `parent` is the epic, in register order.\n    - Then the phase is `register.find(epic.parent)`. Its state comes from its epics: the computed state for this epic, and the cache state (or BACKLOG) for the others.\n    - A parent whose computed state differs from `cache.state_of(parent)` is moved with `adapter.move_item(parent.tool_id, state)`. A `BoardItem` or a `Degradation` gives `cache.moved`. An `SEProjectToolError` gives `cache.queued(parent id, state)` and one WARNING line (`LINE`, `LineKind.WARNING`).\n    - A parent that is missing or has no `tool_id` is skipped, with a DEBUG log.\n    - It never raises.\n\nModule `hscaffold.module.board.move.closing.closing`:\n- `class BoardClosing`:\n  - `LINE: ClassVar[str] = \"{item} cannot be closed: {cause} It stays Done.\"`\n  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n  - `def close(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache` closes in this order:\n    1. `adapter.close_item(record.tool_id)`, then `cache.closed_item(record.roadmap_id)`;\n    2. the epic, once every ticket whose `parent` is the epic is closed in the cache (`close_item`, then `closed_item`);\n    3. the phase, once every epic whose `parent` is the phase is closed;\n    4. once the phase is closed, its `milestone`, with `adapter.close_milestone(milestone)`, when `PmCapability.MILESTONES` is in `adapter.CAPABILITIES`.\n  - An item already closed in the cache is not closed again.\n  - A `Degradation` or an `SEProjectToolError` stops the closing. It prints one WARNING line (`LINE`), and the item stays Done and open in the cache (UC-F6-02 7a). It never raises.\n\nModule `hscaffold.module.board.move.move`:\n- `class BoardMove(BoardFlow)`. `BoardFlow` comes from `hscaffold.module.board.flow` and gives `root`, `console` and `harness()`, which raises `SEBoardConfigRefused` and `SEBoardModuleOff`.\n  - The line templates:\n    - `NO_ITEM_LINE: ClassVar[str] = \"No move of {ticket}: it has no item on the board. Create it with hscaffold board create.\"`\n    - `COLUMN_LINE: ClassVar[str] = \"No move of {ticket} to {state}: the column {column!r} is not on {adapter}. Check project-management.columns in harness.yaml.\"`\n    - `PENDING_LINE: ClassVar[str] = \"The move of {ticket} to {state} is pending: {cause} The next move replays it.\"`\n    - `CREDENTIAL_LINE: ClassVar[str] = \"The move of {ticket} to {state} is pending: {adapter} refused the credential. Set it with hscaffold credentials set.\"`\n    - `DEGRADED_LINE: ClassVar[str] = \"{operation}: {reason} Instead: {instead}\"`\n    - `CACHE_LINE: ClassVar[str] = \"The board cache was not written: {cause}\"`\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, board_file: Optional[BoardFile] = None, cache_file: Optional[BoardCacheFile] = None, logger: Optional[Logger] = None) -> None`. `BoardFile` comes from `hscaffold.module.board.board.file.file`. Defaults: `BoardFile(root)`, `BoardCacheFile(root)`, and the adapter built at the first move.\n  - `def state_of(self, step: TicketStep) -> TicketState`, with `match`: PLAN_WRITTEN gives PLANNED, RUN_STARTED gives RUNNING, PULL_REQUEST_OPEN gives IN_REVIEW and MERGED gives DONE.\n  - `def step(self, ticket_id: str, step: TicketStep) -> BoardMoveOutcome` returns `self.move(ticket_id, self.state_of(step))`.\n  - `def move(self, ticket_id: str, state: TicketState) -> BoardMoveOutcome` never raises. It goes through these steps:\n    1. `self.harness()`: `SEBoardModuleOff` gives OFF, with nothing printed. `SEBoardConfigRefused` gives OFF and one WARNING line with its cause.\n    2. `config.project_management.tool` is `ProjectManagementTool.NONE` (a `match`): it returns NO_TOOL, prints nothing and writes no file.\n    3. `mapping = BoardColumn().mapping(config)`. When no adapter was given, `adapter = AdapterLookup().project_tool(config, mapping)` (`hscaffold.extension.adapter.lookup.lookup`).\n    4. `register = board_file.read()`: an `SEBoardCreationFileInvalid` (`hscaffold.module.board.board.exception`), a missing record or a record without `tool_id` gives NO_ITEM and one WARNING line (`NO_ITEM_LINE`).\n    5. `cache = cache_file.read()`, then `cache = PendingReplay(adapter).replay(cache, register, skip=ticket_id)`.\n    6. When `cache.state_of(ticket_id) == state` and no move of the ticket is pending, it returns UNCHANGED: no call for the ticket, and the cache is written.\n    7. When `BoardColumn().missing(adapter, mapping, state)` is not None, it returns COLUMN_MISSING with one WARNING line (`COLUMN_LINE`, naming `state.value` and the column). No move is made and nothing is queued.\n    8. `adapter.move_item(record.tool_id, state)`:\n       - a `BoardItem` gives MOVED and `cache.moved`;\n       - a `Degradation` gives DEGRADED, one WARNING line (`DEGRADED_LINE`) and `cache.moved`;\n       - an `SEProjectToolColumnError` gives COLUMN_MISSING (`COLUMN_LINE`);\n       - an `SEProjectToolUnauthorizedError` gives PENDING, one line (`CREDENTIAL_LINE`) and `cache.queued`;\n       - any other `SEProjectToolError` from `check_columns` or `move_item` (unreachable, refused, transition, rate-limited) gives PENDING, one line (`PENDING_LINE`, with `error.cause`) and `cache.queued`.\n    9. After MOVED or DEGRADED, `cache = ParentMove(adapter, self.console).follow(cache, register, record)`. When `state` is DONE and `config.board` is None or `config.board.close_done` is true, `cache = BoardClosing(adapter, self.console).close(cache, register, record)`.\n    10. `cache_file.write(cache)`: an `SEBoardMoveCacheUnwritable` gives one WARNING line (`CACHE_LINE`), and the outcome is kept.\n  - It prints exactly one line for a failed move of the ticket. It reads the tracked board file and never writes it. It never calls `assign` or `unassign`, and logs no credential.\n\nUsed by these classes and built by other tasks of this plan:\n- `BoardCache` (`hscaffold.model.module.board.cache.cache`): `entries`, `pending`, `find(roadmap_id) -> Optional[CacheEntry]`, `state_of(roadmap_id) -> Optional[TicketState]`, `is_closed(roadmap_id) -> bool`, `moved(roadmap_id, state) -> BoardCache`, `closed_item(roadmap_id) -> BoardCache` and `queued(roadmap_id, state) -> BoardCache`.\n- `PendingMove(roadmap_id: str, state: TicketState)` (`hscaffold.model.module.board.cache.pending.pending`).\n- `BoardMoveOutcome` and `TicketStep` (`hscaffold.model.module.board.move.enums`), with the values `column-missing`, `degraded`, `moved`, `no-item`, `no-tool`, `off`, `pending` and `unchanged`, and `merged`, `plan-written`, `pull-request-open` and `run-started`.\n- `BoardColumn().mapping(config) -> ColumnMapping` and `BoardColumn().missing(adapter, mapping, state) -> Optional[str]` (`hscaffold.module.board.column.column`).\n- `ParentColumn().state(children) -> TicketState` (`hscaffold.module.board.column.parent.parent`).\n- `BoardCacheFile(root)` (`hscaffold.module.board.move.cache.cache`), with `path() -> Path` (`<git-dir>/hscaffold/board-items.json`), `read() -> BoardCache` (never raises) and `write(cache) -> None`, which raises `SEBoardMoveCacheUnwritable` (`hscaffold.module.board.move.exception`).\n- From the prerequisites: `BoardRecord` and `BoardRegister` (T6.01, `find(roadmap_id)`), and `ProjectToolAdapter.move_item`, `check_columns`, `close_item`, `close_milestone` and `CAPABILITIES`.\n\nTest helper `tests/module/board/move/stand_in_tool.py`:\n- `class StandInTool(ProjectToolAdapter)`:\n  - `ID: ClassVar[str] = \"stand-in\"`, `DISPLAY_NAME: ClassVar[str] = \"Stand-in\"`, `CAPABILITIES = frozenset({PmCapability.TRANSITIONS, PmCapability.MILESTONES, PmCapability.ASSIGNEES})`\n  - `def __init__(self, mapping: Optional[ColumnMapping] = None) -> None`\n  - Attributes:\n    - `items: Dict[str, BoardItem]`, by tool id;\n    - `calls: List[str]`, one entry per write: `\"move <tool id> <state value>\"`, `\"close <tool id>\"` or `\"close-milestone <name>\"`;\n    - `unreachable: bool = False`: every operation raises `SEProjectToolUnreachableError(self.ID, operation, \"The tool cannot be reached.\", \"Try again later.\")`;\n    - `unauthorized: bool = False`: `check_columns` and `move_item` raise `SEProjectToolUnauthorizedError`;\n    - `missing: List[TicketState] = []`, returned by `check_columns`;\n    - `refuse_close: bool = False`: `close_item` raises `SEProjectToolRefusedError`;\n    - `degrade_moves: bool = False`: `move_item` returns a `Degradation`.\n  - `move_item` keeps the item's `assignee` and returns the item with `column=state`. `close_item` sets `closed`. The other operations return minimal values.\n  - A stand-in per adapter is `type(\"StandInOfAdapter\", (StandInTool,), {\"ID\": adapter_id, \"DISPLAY_NAME\": adapter_id})()`.\n\nFixtures in `tests/module/board/move/conftest.py`:\n- `ADAPTER_IDS = [\"github-projects\", \"jira\", \"gitlab\", \"linear\", \"notion\", \"shortcut\", \"trello\"]`\n- `adapter_id`, parametrised over `ADAPTER_IDS`.\n- `make_tool(adapter_id)`: a `StandInTool` holding the items `P1`, `E1.1`, `E1.2`, `T1.01` and `T1.02` (parent `E1.1`) and `T1.03` (parent `E1.2`), with tool ids `#1` to `#6`. `T1.01` is assigned to a `ToolAccount` (`hscaffold.model.extension.adapter.pm.tool.account.account`), and the phase has the milestone `P1`.\n- `make_root(folder, tool, columns=None, board=True)`: a Git repository (`git init`, a local user name and email, one commit) holding `harness.yaml` (`project-management.tool` set to `tool`, an optional `columns` mapping, `modules.board` set to `board`) and `.hscaffold/board.json`, the `BoardRegister` of the same records written with `BoardFile`. Everything is committed, so `git status --porcelain` prints nothing.\n- `root`, built from `tmp_path` and `adapter_id`; `tool`; and `console`, a `TerminalConsole()`.",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "README of the board module: columns and moves",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/board/README.md"
    ],
    "brief": "Update `src/hscaffold/module/board/README.md` for the two new folders, `column/` and `move/`. Use the shape of the `readme` skill (`.claude/skills/readme/`) and keep the root README's header and the existing sections (TKT-29, REQ-T11-01).\n\nExplain in prose how a card moves:\n- the step of a ticket command is named as a state, and `project-management.columns` gives its column, with the six defaults;\n- the adapter's `move_item` moves the item, and the untracked cache in the Git folder records the column, so no tracked file changes;\n- the epic and the phase follow their children, with the rule that a parent whose children only wait never shows as Running;\n- on Done, the items are closed, then the epics, phases and milestones;\n- a tool that is down leaves the move pending, replayed by the next move, and never stops a run;\n- no tool means no move.\n\nAdd the new classes (`BoardColumn`, `ParentColumn`, `BoardCacheFile`, `PendingReplay`, `ParentMove`, `BoardClosing` and `BoardMove`) to the existing Mermaid class diagram, and a Mermaid flowchart of one move. Say that `BoardMove.step(ticket_id, TicketStep)` is the one call each ticket command makes, and that wiring it into the plan, run and finish commands comes after T5.24 releases `src/hscaffold/module/ticket/README.md`.\n\nLink UC-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), FL-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md), BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), BR-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) and REQ-T04-05 (docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md), as relative links from the README.\n\nDo not draw or touch `.graphify/` (TKT-29). Write British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` prints nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
