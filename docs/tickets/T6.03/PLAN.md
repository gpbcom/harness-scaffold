# 🎫 T6.03: Board in the terminal

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md)
- [🖥️ S-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md)
- [📌 REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
- [📏 BR-F6-02 Moving a card never changes a tracked file](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)
- [📏 BR-F6-05 One board item per phase, epic and ticket](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [📏 BR-F5-08 The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📌 REQ-T09-05 Narrow terminals](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)
- [📌 REQ-T09-07 Colours and icons in every output](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)
- [📌 REQ-T04-06 No tool: the roadmap in files only](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)
- [📜 D32 A colourised terminal with icons](../../specs/06-decisions/product/d32-colourised-terminal-with-icons.md)
- [Git host interface](../../technical/interfaces/git-host.md#operations)
- [Project-management tool interface](../../technical/interfaces/pm-tool.md#operations)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Accessibility](../../specs/05-non-functional/accessibility.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T6.03 builds `hscaffold board`, the board shown in the terminal (UC-F6-03, S-F6-01). It is planned as 19 tasks in four layers.

Wave 1 has nine test-writer tasks:
- K01: the view models.
- K02: the terminal-kit view, including one snapshot test per state of the S-F6-01 screen, rich and plain.
- K03: the ticket states read from the files.
- K04: the worktree and pull-request links.
- K05: the `--sync` refresh.
- K06: the advice lines, at most three.
- K07: the screen builder.
- K08: the board flow.
- K09: the command.

The implementation then runs in three steps:
- Wave 2: K10 writes the Pydantic models in `model/module/board/view/`, the folder kept apart from the layers. K14 writes `BoardSync` in the same wave, since it uses none of the new models.
- Wave 3: K11 writes the `BoardScreenView` of `core/terminal/output/view/board/`. K12, K13, K15 and K16 write `TicketStateReader`, `TicketLinkReader`, `BoardAdvice` and `BoardScreenBuilder` in `module/board/view/`.
- Then K17 writes `BoardView`, the flow on `BoardFlow`, and K18 writes `ShowCommand` in `command/board/show/show.py` and wires it into `BoardCommand`. A Typer group callback runs it when `hscaffold board` has no subcommand.

K19, a doc-writer task, last updates the three READMEs that are not containers: `module/board`, `model/module/board` and `core/terminal`.

No task touches a file another open ticket holds. `StartRule` (held by T6.10) and `ProjectToolAdapter` are only imported, and the `command/` README is a container's, so it is left to the run.

## 🧐 Assumptions

- The options `--sync`, `--plain`, `--phase <id>` and `--json` are Proposed in UC-F6-03 and S-F6-01. The roadmap row names only the command and its plain form; the options are built because the screen it names lists them, with the Proposed names.
- The roadmap row lists ready to start, planned, running, in review and done; S-F6-01 also shows a Backlog column, and BR-F6-06 fixes six states. The screen shows all six, and leaves out an empty column.
- The roadmap row puts the command in `src/hscaffold/command/board/show.py`, while UC-F6-03 types it as `hscaffold board` with no subcommand. The command typed is `hscaffold board`, and the file of the row holds it.
- The wording of the unreachable-host cell differs: UC-F6-03 says "unknown" and S-F6-01 shows `?`. The use case's word is followed, so that the plain form says it in words.
- The assignee on a ticket line is shown when a claim exists, as S-F6-01 says; the grouping by person is left to T6.12.
- No design page of `docs/technical/` describes the board view itself; the interface pages and the repository layout are the closest, and the use case and screen carry the behaviour.
- The relayed request ('Resume') and the background notes about T6.10, T7.05 and T5.21 were addressed to the coordinator, not to the planner. Nothing in this plan acts on them (TKT-19).
- `src/hscaffold/command/board/` already holds five Python files (board.py, branches.py, create.py, publish.py, release.py). The planner facts reported no folder at the limit because they read `command/board/show.py` as a folder. To keep the five-file limit, the file the roadmap row names goes in the sub-folder `src/hscaffold/command/board/show/show.py`, with its tests in `tests/command/board/show/`.
- S-F6-01 is a terminal screen, not a front-end one, and T6.03 changes nothing in `frontend/`, so no Playwright task applies (TKT-21 is dormant here). The screen's states are covered by the snapshot tests of K02 (Empty, Partial, Done, No tool, Plain Git) and of K08 (Loading, Error).
- `hscaffold board` with no subcommand runs a Typer group callback (`invoke_without_command=True`, `no_args_is_help` off). A command class may hold no branch, so the module's `BoardView.entry` gets `ctx.invoked_subcommand` and `ctx.exit` and returns without showing the board when a subcommand such as `branches` is invoked.
- REQ-T09-07 gives icons for the board columns but no ASCII marker. In plain output each column's lowercase word (done, running, review, planned, ready, backlog) is its marker, at the start of the column line and of every ticket line, one ticket per line, as S-F6-01 says.
- With no project-management tool, the local cache is ignored and every column comes from the files (BR-F6-06). The rules are: merged gives Done; finished but unmerged, or the run complete, gives In review; the run started gives Running; a ticket folder with PLAN.md gives Planned; every prerequisite done gives Ready; anything else is Backlog.
- Without `--sync`, the project-management tool is never built or called, so the screen never waits for it (NFR-PERF-06). With `--sync`, `list_items` refreshes the cache in the Git folder, which is the command's only write (BR-F6-02).
- "Ready tickets the start rule accepts now" are the Ready tickets whose StartRule verdict is READY, or whose only reason is the missing approved plan, since a Ready ticket is still to be planned. The advice suggests `hscaffold ticket plan <id>`, as S-F6-01 shows.
- A roadmap with no phase page gives the Empty state and exit 0 (acceptance criterion 10). A malformed roadmap gives the Error state and exit 1, the only case with no usable data. A refused or missing harness.yaml, or the board module off, propagate as in the other board commands.
- An unknown `--phase <id>` is refused with `No phase <id> in the roadmap.` and the usage exit code 2. The specifications do not say what it does.
- The tool named in the header and in the warning is the configured value of `project-management.tool` (for example `github`), not a display name such as "GitHub Projects".
- The age of the cached data is the cache file's modification time. It is written as `N s`, `N min`, `N h` or `N day(s)`, as in the mock-up's "synced 2 min ago" and "2 days old".
- Following TICKET.md, an unreachable host's cell reads `PR unknown` in words. Pull requests are looked up only for tickets with a local branch, found with `BranchTicket.of_branch`, so a roadmap of 500 tickets makes no call for the tickets not started.
- The Planned line's "plan awaits approval" note in the mock-up is not in the screen's fields table and is left out. The assignee is the person of the ticket's live claim in the claim register.
- `--json` prints `BoardScreen` with kebab-case keys (D38), sorted, through the console and with no colour.
- `StartRule` (module/ticket/start/rule/rule.py, held by T6.10) and `ProjectToolAdapter` (extension/adapter/pm/tool.py, held by T6.10) are imported only, never changed. If T6.10 changes `StartRule.judge`, K15 follows its merged signature.
- The READMEs owned by K19 are the three README folders that are not containers: module/board, model/module/board and core/terminal. `src/hscaffold/command/README.md` is a container's (command/qa/ has its own README) and is held by T5.18, so no task owns it.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K20](#k20) | 8 of 10 |
| 2 | [K10](#k10), [K14](#k14) | 2 of 2 |
| 3 | [K11](#k11), [K12](#k12), [K13](#k13), [K15](#k15), [K16](#k16), [K22](#k22) | 6 of 6 |
| 4 | [K17](#k17) | 1 of 1 |
| 5 | [K18](#k18), [K23](#k23) | 2 of 2 |
| 6 | [K19](#k19) | 1 of 1 |
| 7 | [K24](#k24) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the board view models | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K02](#k02) Snapshot tests of the board screen in the terminal kit, one per screen state | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K03](#k03) Tests of the ticket states computed from the files | 🧪 test-writer | none | [K12](#k12), [K23](#k23) |
| 1 | [K04](#k04) Tests of the worktree and pull request links of the tickets | 🧪 test-writer | none | [K13](#k13), [K23](#k23) |
| 1 | [K05](#k05) Tests of the --sync refresh of the board cache | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests of the advice lines of the board | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests of the builder of the phase blocks | 🧪 test-writer | none | [K16](#k16), [K23](#k23) |
| 1 | [K08](#k08) Tests of the board flow: build, sync, degrade and print | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K09](#k09) Tests of the hscaffold board command | 🧪 test-writer | none | [K18](#k18) |
| 2 | [K10](#k10) Board view models | 🐍 implementer | [K01](#k01) | [K11](#k11), [K12](#k12), [K13](#k13), [K15](#k15), [K16](#k16), [K19](#k19), [K22](#k22) |
| 2 | [K14](#k14) The --sync refresh of the board cache | 🐍 implementer | [K05](#k05) | [K17](#k17) |
| 3 | [K11](#k11) Board screen view of the terminal kit | 🐍 implementer | [K02](#k02), [K10](#k10) | [K17](#k17), [K19](#k19) |
| 3 | [K12](#k12) Ticket states computed from the files | 🐍 implementer | [K03](#k03), [K10](#k10) | [K17](#k17), [K23](#k23) |
| 3 | [K13](#k13) Worktree and pull request links of the tickets | 🐍 implementer | [K04](#k04), [K10](#k10) | [K17](#k17), [K23](#k23) |
| 3 | [K15](#k15) Advice lines of the board | 🐍 implementer | [K06](#k06), [K10](#k10) | [K17](#k17) |
| 3 | [K16](#k16) Builder of the phase blocks | 🐍 implementer | [K07](#k07), [K10](#k10) | [K17](#k17), [K23](#k23) |
| 4 | [K17](#k17) The board flow behind hscaffold board | 🐍 implementer | [K08](#k08), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | [K18](#k18), [K19](#k19), [K23](#k23) |
| 5 | [K18](#k18) The hscaffold board command and its options | 🐍 implementer | [K09](#k09), [K17](#k17) | [K19](#k19) |
| 6 | [K19](#k19) READMEs of the board module, its models and the terminal kit | 📝 doc-writer | [K10](#k10), [K11](#k11), [K17](#k17), [K18](#k18) | [K24](#k24) |
| 1 | [K20](#k20) Tests of the board's state and link result models | 🧪 test-writer | none | [K22](#k22) |
| 3 | [K22](#k22) The board's state and link result models | 🐍 implementer | [K10](#k10), [K20](#k20) | [K23](#k23), [K24](#k24) |
| 5 | [K23](#k23) The readers and the builder return and take the result models | 🐍 implementer | [K03](#k03), [K04](#k04), [K07](#k07), [K12](#k12), [K13](#k13), [K16](#k16), [K17](#k17), [K22](#k22) | [K24](#k24) |
| 7 | [K24](#k24) READMEs name the board's result models | 📝 doc-writer | [K19](#k19), [K22](#k22), [K23](#k23) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the board view models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Snapshot tests of the board screen in the terminal kit, one per screen state"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the ticket states computed from the files"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the worktree and pull request links of the tickets"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the --sync refresh of the board cache"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the advice lines of the board"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the builder of the phase blocks"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the board flow: build, sync, degrade and print"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the hscaffold board command"]:::test_writer
    K20["K20 · 🧪 test-writer<br/>Tests of the board's state and link result models"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Board view models"]:::implementer
    K14["K14 · 🐍 implementer<br/>The --sync refresh of the board cache"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Board screen view of the terminal kit"]:::implementer
    K12["K12 · 🐍 implementer<br/>Ticket states computed from the files"]:::implementer
    K13["K13 · 🐍 implementer<br/>Worktree and pull request links of the tickets"]:::implementer
    K15["K15 · 🐍 implementer<br/>Advice lines of the board"]:::implementer
    K16["K16 · 🐍 implementer<br/>Builder of the phase blocks"]:::implementer
    K22["K22 · 🐍 implementer<br/>The board's state and link result models"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K17["K17 · 🐍 implementer<br/>The board flow behind hscaffold board"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K18["K18 · 🐍 implementer<br/>The hscaffold board command and its options"]:::implementer
    K23["K23 · 🐍 implementer<br/>The readers and the builder return and take the result models"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K19["K19 · 📝 doc-writer<br/>READMEs of the board module, its models and the terminal kit"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K24["K24 · 📝 doc-writer<br/>READMEs name the board's result models"]:::doc_writer
  end
  K01 --> K10
  K05 --> K14
  K02 --> K11
  K10 --> K11
  K03 --> K12
  K10 --> K12
  K04 --> K13
  K10 --> K13
  K06 --> K15
  K10 --> K15
  K07 --> K16
  K10 --> K16
  K08 --> K17
  K11 --> K17
  K12 --> K17
  K13 --> K17
  K14 --> K17
  K15 --> K17
  K16 --> K17
  K09 --> K18
  K17 --> K18
  K10 --> K19
  K11 --> K19
  K17 --> K19
  K18 --> K19
  K10 --> K22
  K20 --> K22
  K03 --> K23
  K04 --> K23
  K07 --> K23
  K12 --> K23
  K13 --> K23
  K16 --> K23
  K17 --> K23
  K22 --> K23
  K19 --> K24
  K22 --> K24
  K23 --> K24
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the board view models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/module/board/view/test_enums.py`
- `tests/model/module/board/view/link/test_link.py`
- `tests/model/module/board/view/ticket/test_ticket.py`
- `tests/model/module/board/view/phase/test_phase.py`
- `tests/model/module/board/view/screen/test_screen.py`

**Done when:** `uv run pytest tests/model/module/board/view -n 2` collects every test and fails only because the `hscaffold.model.module.board.view` modules do not exist yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check tests/model/module/board/view` prints no error.

**Brief:**

Write the tests of the Pydantic models the board screen is made of, before they exist. They are pinned in `interface`. The specification pages are:
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md
- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md
- The repository layout: docs/specs/03-technical/repository-layout.md

Follow AGENT.md, Tests:
- Each model gets one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Parametrize `test_rejects_bad_values` over every field and its own exception.
- Add tests of the cross-field validators: the cell and pull request mismatch, a duplicate ticket and a duplicate phase. Add tests of `BoardPhaseBlock.in_state`, `columns` (COLUMN_ORDER, empty columns left out), `done_count` and `ticket_count`, and of `BoardScreen.count`.
- Test that more than ADVICE_MAX advice lines are refused, and that `model_dump(mode="json", by_alias=True)` gives kebab-case keys.
- `tests/model/module/board/view/test_enums.py` holds one `TestEnums` class over `BoardDataSource` and `PullRequestCell`: their values, kebab-case, `@unique`.
- Assert the specific exceptions, imported from their `exception` packages. No `__init__.py` in `tests/`, no mocks, and tests named as sentences.

Interface (the tests and the code meet on it): Package hscaffold.model.module.board.view. These are Pydantic v2 models, never dataclasses, and they import only hscaffold.model and hscaffold.core.exception.

Every model:
- has model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True);
- gives every field a Field(description=...) and a @field_validator(..., mode="before") named validate_&lt;field> that raises the field's own exception;
- turns None into the field's default, refuses a bool where an int is expected, strips strings and refuses empty ones.

Every exception subclasses its model's base exception, which subclasses SEInvalidModelException of hscaffold.core.exception.base_exceptions. It is raised with (cause: str, action: str), as SEBoardRegisterInvalidUrl(f"Invalid url: {value!r}.", "Must be a non-empty string.") is. Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

1. hscaffold.model.module.board.view.enums
- @unique class BoardDataSource(StrEnum): CACHE = "cache", FILES = "files", LIVE = "live".
- @unique class PullRequestCell(StrEnum): FOUND = "found", NONE = "none", PLAIN_GIT = "plain-git", UNKNOWN = "unknown".

2. hscaffold.model.module.board.view.link.link: class BoardLink(BaseModel), the worktree and pull request of one ticket.
- CHECKS_FAILED_MIN: ClassVar[int] = 0
- PULL_REQUEST_MIN: ClassVar[int] = 1
- worktree: Optional[str] = None: the worktree folder, relative to the project root, written with /.
- branch: Optional[str] = None
- pull_request: Optional[int] = None: the number, at least PULL_REQUEST_MIN.
- cell: PullRequestCell = PullRequestCell.NONE: a member or its exact value.
- checks_failed: int = 0: at least CHECKS_FAILED_MIN.
- @model_validator(mode="after") validate_cell raises SEBoardLinkCellMismatch when FOUND has no pull_request, when another cell has a pull_request, or when PLAIN_GIT has no branch.
- hscaffold.model.module.board.view.link.exception, file board_link_exceptions.py: SEInvalidBoardLinkException first, then SEBoardLinkCellMismatch, SEBoardLinkInvalidBranch, SEBoardLinkInvalidCell, SEBoardLinkInvalidChecksFailed, SEBoardLinkInvalidPullRequest, SEBoardLinkInvalidWorktree.

3. hscaffold.model.module.board.view.ticket.ticket: class BoardTicketLine(BaseModel), one ticket of the screen.
- TICKET_ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
- REQUIRED: ClassVar[Dict[str, str]] = {"roadmap_id": "roadmap-id", "title": "title", "state": "state"}. A @model_validator(mode="before") validate_required sets a missing required field to None, so that its own validator refuses it.
- roadmap_id: str: matches TICKET_ID_PATTERN.
- title: str
- state: TicketState, from hscaffold.model.extension.adapter.pm.enums: a member or its exact value.
- assignee: Optional[str] = None
- blocked_by: List[str] = []: ticket ids, each matching TICKET_ID_PATTERN.
- link: BoardLink = BoardLink(): a BoardLink or its mapping.
- hscaffold.model.module.board.view.ticket.exception, file board_ticket_line_exceptions.py: SEInvalidBoardTicketLineException first, then SEBoardTicketLineInvalidAssignee, SEBoardTicketLineInvalidBlockedBy, SEBoardTicketLineInvalidLink, SEBoardTicketLineInvalidRoadmapId, SEBoardTicketLineInvalidState, SEBoardTicketLineInvalidTitle.

4. hscaffold.model.module.board.view.phase.phase: class BoardPhaseBlock(BaseModel), one phase block.
- PHASE_ID_PATTERN: ClassVar[str] = r"^P\d+$"
- REQUIRED: ClassVar[Dict[str, str]] = {"roadmap_id": "roadmap-id", "title": "title"}
- COLUMN_ORDER: ClassVar[List[TicketState]] = [TicketState.DONE, TicketState.RUNNING, TicketState.IN_REVIEW, TicketState.PLANNED, TicketState.READY, TicketState.BACKLOG]
- roadmap_id: str: matches PHASE_ID_PATTERN.
- title: str
- tickets: List[BoardTicketLine] = []: lines or their mappings.
- @model_validator(mode="after") validate_tickets raises SEBoardPhaseBlockDuplicateTicket when two lines share a roadmap_id.
- def in_state(self, state: TicketState) -> List[BoardTicketLine]: the lines in that state, in their order.
- def columns(self) -> List[TicketState]: COLUMN_ORDER, keeping only the states that hold a line.
- @property def done_count(self) -> int: the lines in DONE.
- @property def ticket_count(self) -> int: every line.
- hscaffold.model.module.board.view.phase.exception, file board_phase_block_exceptions.py: SEInvalidBoardPhaseBlockException first, then SEBoardPhaseBlockDuplicateTicket, SEBoardPhaseBlockInvalidRoadmapId, SEBoardPhaseBlockInvalidTickets, SEBoardPhaseBlockInvalidTitle.

5. hscaffold.model.module.board.view.screen.screen: class BoardScreen(BaseModel), the whole board screen. It is also the --json document.
- ADVICE_MAX: ClassVar[int] = 3
- DATA_AGE_S_MIN: ClassVar[int] = 0
- REQUIRED: ClassVar[Dict[str, str]] = {"project": "project"}
- project: str
- tool: Optional[str] = None: the configured project-management tool value, None when no tool.
- source: BoardDataSource = BoardDataSource.FILES
- data_age_s: Optional[int] = None: the age of the cached columns in whole seconds, at least DATA_AGE_S_MIN.
- tool_unread: bool = False: True when --sync could not read the tool.
- phases: List[BoardPhaseBlock] = []
- warnings: List[str] = []: each stripped and non-empty.
- advice: List[str] = []: each stripped and non-empty, at most ADVICE_MAX.
- @model_validator(mode="after") validate_phases raises SEBoardScreenDuplicatePhase when two phases share a roadmap_id.
- def count(self, state: TicketState) -> int: the lines in that state across every phase.
- hscaffold.model.module.board.view.screen.exception, file board_screen_exceptions.py: SEInvalidBoardScreenException first, then SEBoardScreenDuplicatePhase, SEBoardScreenInvalidAdvice, SEBoardScreenInvalidDataAge, SEBoardScreenInvalidPhases, SEBoardScreenInvalidProject, SEBoardScreenInvalidSource, SEBoardScreenInvalidTool, SEBoardScreenInvalidToolUnread, SEBoardScreenInvalidWarnings.

model_dump(mode="json", by_alias=True) gives kebab-case keys: roadmap-id, blocked-by, pull-request, checks-failed, data-age-s, tool-unread.

### <a id="k02"></a>K02: Snapshot tests of the board screen in the terminal kit, one per screen state

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/core/terminal/output/view/board/board/helpers.py`
- `tests/core/terminal/output/view/board/board/test_plain.py`
- `tests/core/terminal/output/view/board/board/test_rich.py`
- `tests/core/terminal/output/view/board/board/test_narrow.py`
- `tests/core/terminal/output/view/board/board/test_state.py`

**Done when:** `uv run pytest tests/core/terminal/output/view/board -n 2` collects every test and fails only because `hscaffold.core.terminal.output.view.board.board` and the board view models do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `BoardScreenView`, the terminal-kit view that prints a `BoardScreen`. It is pinned in `interface`. It is the screen S-F6-01, so write one test per screen state that the screen page shows: Empty, Partial (tool unread and host unknown), Done, No tool and Plain Git. Loading and Error are printed by the board flow and are tested elsewhere.

The pages are:
- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- REQ-T09-03: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md
- REQ-T09-05: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md
- REQ-T09-07: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md
- D32: docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md
- The accessibility budget: docs/specs/05-non-functional/accessibility.md
- The platforms budget: docs/specs/05-non-functional/platforms.md

Build a `TerminalConsole(ModeProbe(environment=..., stdout=io.StringIO(), stdin=..., plain=...))` and read what it wrote.
- `test_plain.py` holds exact plain snapshots (`plain=True`, no TTY): no ESC byte, no CR, only ASCII, the same bytes on every system, one ticket per line, each ticket line starting with its column word.
- `test_rich.py` drives rich mode through stand-in TTY streams, as `tests/core/terminal/` already does. It checks the icons, that each icon goes with its name and count, and that NO_COLOR gives plain output.
- `test_narrow.py` covers a width under 80: the details on a second line and titles cut with an ellipsis.
- `test_state.py` holds one test per screen state.
- `helpers.py` holds the shared screens and the snapshot texts. Module-level constants are allowed there, as in `tests/module/board/move/conftest.py`.

Keep every line under 100 columns. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Models it prints. They live in hscaffold.model.module.board.view, are frozen, forbid extra keys and have kebab-case aliases:
- .enums: BoardDataSource(StrEnum) CACHE="cache", FILES="files", LIVE="live"; PullRequestCell(StrEnum) FOUND="found", NONE="none", PLAIN_GIT="plain-git", UNKNOWN="unknown".
- .link.link.BoardLink: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=NONE, checks_failed: int=0. FOUND needs a pull_request, the other cells none, and PLAIN_GIT a branch.
- .ticket.ticket.BoardTicketLine: roadmap_id: str (T&lt;n>.&lt;nn>), title: str, state: TicketState (hscaffold.model.extension.adapter.pm.enums), assignee: Optional[str]=None, blocked_by: List[str]=[], link: BoardLink=BoardLink().
- .phase.phase.BoardPhaseBlock: roadmap_id: str (P&lt;n>), title: str, tickets: List[BoardTicketLine]=[]. COLUMN_ORDER = [DONE, RUNNING, IN_REVIEW, PLANNED, READY, BACKLOG]. def in_state(self, state: TicketState) -> List[BoardTicketLine]; def columns(self) -> List[TicketState] (the non-empty states, in COLUMN_ORDER); @property done_count -> int; @property ticket_count -> int.
- .screen.screen.BoardScreen: project: str, tool: Optional[str]=None, source: BoardDataSource=FILES, data_age_s: Optional[int]=None, tool_unread: bool=False, phases: List[BoardPhaseBlock]=[], warnings: List[str]=[], advice: List[str]=[] (at most ADVICE_MAX=3). def count(self, state: TicketState) -> int.

Module hscaffold.core.terminal.output.view.board.board: class BoardScreenView(TerminalView[BoardScreen]). The base is hscaffold.core.terminal.output.view.view.TerminalView, whose __init__(console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) sets self.console and self.logger.

ClassVars:
- COMMAND: ClassVar[str] = "board"
- WIDE_COLS_MIN: ClassVar[int] = 80
- TITLE_COLS_MAX: ClassVar[int] = 24
- COLUMN_ICONS: ClassVar[Dict[TicketState, str]] = {BACKLOG: "📥", READY: "🟢", PLANNED: "📋", RUNNING: "🔄", IN_REVIEW: "👀", DONE: "🏁"}
- COLUMN_NAMES: ClassVar[Dict[TicketState, str]] = {BACKLOG: "Backlog", READY: "Ready", PLANNED: "Planned", RUNNING: "Running", IN_REVIEW: "In review", DONE: "Done"}
- COLUMN_WORDS: ClassVar[Dict[TicketState, str]] = {BACKLOG: "backlog", READY: "ready", PLANNED: "planned", RUNNING: "running", IN_REVIEW: "review", DONE: "done"}
- COMPACT: ClassVar[FrozenSet[TicketState]] = frozenset({DONE, READY, BACKLOG})
- EMPTY_LINE: ClassVar[str] = "The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create."
- NO_TOOL_LINE: ClassVar[str] = "No project-management tool is configured. Columns are computed from the files."
- TOOL_UNREAD_LINE: ClassVar[str] = "{tool} could not be read. Showing the cache, {age} old."
- TOOL_UNREAD_BARE_LINE: ClassVar[str] = "{tool} could not be read. Showing the cache."
- PLAIN_GIT_CELL: ClassVar[str] = "PR none (plain Git), branch {branch}"
- UNKNOWN_CELL: ClassVar[str] = "PR unknown"

Methods:
- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
- def age_text(self, age_s: int) -> str: under 60 gives f"{age_s} s"; under 3600 gives f"{age_s // 60} min"; under 86400 gives f"{age_s // 3600} h"; otherwise days = age_s // 86400 gives "1 day" when days == 1, else f"{days} days".
- def display(self, shown: BoardScreen) -> None: prints the whole screen through self.console and never through print. It raises nothing.

What display prints, in order. plain = console.probe.is_plain(); width = console.probe.width(); narrow = width is not None and width &lt; WIDE_COLS_MIN.

1. The header, through console.header(COMMAND, title). Plain gives "board: &lt;title>" then a rule of "-". Rich gives "🗂️ board: &lt;title>" then a rule.
   - title = f"{project} roadmap on {tool or 'no tool'}, {freshness}, {count(RUNNING)} running, {count(IN_REVIEW)} in review".
   - freshness is "live" for LIVE, f"synced {age_text(data_age_s)} ago" for CACHE with an age, "cached" for CACHE without one, and "from the files" for FILES.
2. When tool is None: console.line(LineKind.INFORMATION, NO_TOOL_LINE).
3. When tool_unread: console.line(LineKind.WARNING, TOOL_UNREAD_LINE.format(tool=tool, age=age_text(data_age_s))), or TOOL_UNREAD_BARE_LINE.format(tool=tool) when data_age_s is None.
4. Each warning: console.line(LineKind.WARNING, warning).
5. When phases is empty: console.line(LineKind.INFORMATION, EMPTY_LINE). Otherwise, for each phase, one empty line, then the phase line f"{roadmap_id} {title} [done {done_count}/{ticket_count}]". Then, for each state of phase.columns():
   - Plain: the column line f"  {COLUMN_WORDS[s]} ({n})", then one line per ticket, f"    {COLUMN_WORDS[s]} {id} {title}{details}".
   - Rich, state in COMPACT: one line f"  {COLUMN_ICONS[s]} {COLUMN_NAMES[s]} ({n})  " + "  ".join(items). An item is the ticket id, plus f" waits for {' '.join(blocked_by)}" when a BACKLOG ticket has blocked_by.
   - Rich, other states: the line f"  {COLUMN_ICONS[s]} {COLUMN_NAMES[s]} ({n})", then one line per ticket, f"    {id} {title}{details}".
6. Each advice line: one empty line before the first, then console.line(LineKind.NEXT_STEP, line) for each. That gives "💡 next step ...", or "[next] next step ..." in plain.

The details of a ticket line:
- details = "" when there are no parts, else ", " + ", ".join(parts).
- The parts, in order: the assignee when set; the link parts; f"waits for {' '.join(blocked_by)}" for a BACKLOG ticket with blocked_by.
- The link parts: FOUND gives [f"PR #{pull_request}"], plus f"checks: {checks_failed} failed" when checks_failed > 0. PLAIN_GIT gives [PLAIN_GIT_CELL.format(branch=branch)]. UNKNOWN gives [UNKNOWN_CELL], plus f"worktree {worktree}" when set. NONE gives [f"worktree {worktree}"] when set, else [].

Narrow terminals:
- A title wider than TITLE_COLS_MAX columns (console.cell_width) is cut to TITLE_COLS_MAX - 1 columns plus "…" in rich, and to TITLE_COLS_MAX - 3 plus "..." in plain.
- The details move to a second line, f"      {', '.join(parts)}" (six spaces).
- A plain pipe has width None, so it is never narrow.

Indentation is kept. Plain lines go through console.write. Rich lines go through console.renderer().print(rich.text.Text(...), soft_wrap=True): the phase line in ThemeRole.ACCENT and each column lead styled by its state. No line is wider than 100 columns.

### <a id="k03"></a>K03: Tests of the ticket states computed from the files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/module/board/view/state/test_state.py`

**Done when:** `uv run pytest tests/module/board/view/state -n 2` collects the tests and fails only because `hscaffold.module.board.view.state.state` does not exist yet. `uv run pytest tests/convention -n 2` passes. After the no-dictionary change, the tests fail only because the models it names do not exist yet or the readers still return dictionaries.

**Brief:**

Write the tests of `TicketStateReader`, which gives each ticket of the roadmap its column. A ticket takes the cached column when the board cache has one, and otherwise a column computed from the files and the repository. The interface is pinned in `interface`. The pages are:
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md ("With no tool, there is no column: the states are shown from the files.")
- REQ-T04-06: docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md
- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md

Use a real Git repository in tmp_path, as `tests/module/ticket/start/` and `tests/module/board/move/conftest.py` do. Give a stand-in `DoneTickets` and `TicketRunRecord` through the constructor where a real journal is impractical. A stand-in subclass in its own file is not needed if the real ones work on the tmp repository.

Cover these cases:
- each of the six states from the files;
- a cached column winning over the files;
- an epic or phase record left out;
- a ticket whose prerequisite is not done staying in backlog;
- the files left unchanged afterwards: `git status --porcelain` is the same before and after.

Async code runs through `asyncio.run`, never an async test. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module hscaffold.module.board.view.state.state: class TicketStateReader.

It is built on these existing names:
- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind: BoardItemKind, title, parent, blocked_by: List[str], milestone.
- hscaffold.model.extension.adapter.pm.enums: BoardItemKind.TICKET; TicketState BACKLOG, READY, PLANNED, RUNNING, IN_REVIEW, DONE.
- hscaffold.model.module.board.cache.cache.BoardCache: def state_of(self, roadmap_id: str) -> Optional[TicketState].
- hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch): def finished(self) -> Set[str]; async def merged(self) -> Set[str].
- hscaffold.module.ticket.start.rule.record.record.TicketRunRecord(root): async def started(self, ticket_id: str) -> bool; async def complete(self, ticket_id: str) -> bool.
- hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder): def exists(self) -> bool.
- hscaffold.model.core.config.harness.config.config.HarnessConfig: config.git.development_branch.

TICKETS_FOLDER: ClassVar[str] = "docs/tickets"

def __init__(self, root: Path, config: HarnessConfig, done: Optional[DoneTickets] = None, record: Optional[TicketRunRecord] = None, logger: Optional[Logger] = None) -> None
- done defaults to DoneTickets(root, config.git.development_branch).
- record defaults to TicketRunRecord(root).

async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> Dict[str, TicketState]
- Returns one entry per record of kind BoardItemKind.TICKET, keyed by roadmap_id. Phase and epic records are left out.
- For each ticket: when cache.state_of(id) is not None, that state. Otherwise the first rule that holds:
  1. id in await done.merged() gives DONE.
  2. id in done.finished(), or await record.complete(id), gives IN_REVIEW.
  3. await record.started(id) gives RUNNING.
  4. TicketPlanFile(root / TICKETS_FOLDER / id).exists() gives PLANNED.
  5. Every id of blocked_by in merged | finished gives READY.
  6. Otherwise BACKLOG.
- merged and finished are read once per call.
- Nothing is written, and nothing is raised for a ticket with no folder.
- The caller passes an empty BoardCache() when no project-management tool is configured.

The no-dictionary change, asked by the person: a publicly exposed method never returns a raw dictionary (`Dict[...]`, `Mapping[...]`, nor a tuple holding one); it returns a Pydantic model. `states` now returns a `BoardStates`, one `StateEntry` per ticket record in the order of the records. Change the tests of `tests/module/board/view/state/test_state.py` to read a ticket's state with `state_of` and the order with `ticket_ids`, keeping every case they check now. Where this differs from the interface above, the no-dictionary change wins. Change no other file (TKT-19).

The models and signatures of the no-dictionary change:
Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).

Every model has model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode="before") named validate_&lt;field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.
- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).
- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.
- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.

2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.
- entries: List[StateEntry] = []; None becomes [].
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.
- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.
- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.
- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.

3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.
- roadmap_id: str, required, validated as StateEntry.roadmap_id is.
- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.
- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.

4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.
- entries: List[LinkEntry] = []; None becomes [].
- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.
- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.
- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.

5. The readers and the builder use them (hscaffold.module.board.view):
- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.
- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.
- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).
- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.
- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.

### <a id="k04"></a>K04: Tests of the worktree and pull request links of the tickets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/module/board/view/link/test_link.py`
- `tests/module/board/view/link/stand_in_host.py`

**Done when:** `uv run pytest tests/module/board/view/link -n 2` collects the tests and fails only because `hscaffold.module.board.view.link.link` and the board view models do not exist yet. `uv run pytest tests/convention -n 2` passes. After the no-dictionary change, the tests fail only because the models it names do not exist yet or the readers still return dictionaries.

**Brief:**

Write the tests of `TicketLinkReader`, which reads each ticket's branch and worktree from Git and its pull request and checks from the Git host adapter. The interface is pinned in `interface`. The pages are:
- UC-F6-03, main flow 4 and the error flows 4a and A5: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- S-F6-01, the Partial and Plain Git states: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- The Git host interface (`find_pull_request`, `get_pull_request`, `check_status`): docs/technical/interfaces/git-host.md
- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md
- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md

Use a real Git repository in tmp_path, with branches such as `feature/T6.03` and a linked worktree. `stand_in_host.py` holds one class, a `GitHostAdapter` subclass that answers from data given to its constructor and can raise `SEGitHostUnreachableError`. Look at the existing Git host stand-ins in `tests/` for the abstract methods to fill.

Cover these cases:
- a found pull request with its failed checks counted;
- no pull request;
- a `Degradation` giving `unknown`;
- an unreachable host giving every cell `unknown` and exactly one warning naming the adapter's ID;
- plain Git giving `plain-git` with the branch and no host call;
- a ticket with no branch;
- the worktree path relative to the root, with `/`;
- no Git repository giving empty links and no error.

Coroutines run through `asyncio.run`. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Model it returns: hscaffold.model.module.board.view.link.link.BoardLink, frozen, kebab-case aliases.
- Fields: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=PullRequestCell.NONE, checks_failed: int=0.
- FOUND needs a pull_request, the other cells none, and PLAIN_GIT a branch.
- hscaffold.model.module.board.view.enums.PullRequestCell(StrEnum): FOUND="found", NONE="none", PLAIN_GIT="plain-git", UNKNOWN="unknown".

Existing names it is built on:
- hscaffold.extension.adapter.git.host.GitHostAdapter: ID; def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]; def check_status(self, ref: str) -> Union[List[CheckRun], Degradation].
- hscaffold.model.extension.adapter.git.pull.request.request.PullRequest: number, address, head, base, state.
- hscaffold.model.extension.adapter.git.run.check.run.CheckRun: name, state: CheckState.
- hscaffold.model.extension.adapter.git.enums.CheckState.FAILURE.
- The family hscaffold.model.extension.adapter.git.exception.SEGitHostError and its SEGitHostUnreachableError.
- hscaffold.core.git.process.process.GitProcess: await call(args: List[str], folder: Path) -> str, raising hscaffold.core.git.exception.SEGitError.
- hscaffold.module.board.branch.ticket.ticket.BranchTicket: def of_branch(self, name: str) -> Optional[str].

Module hscaffold.module.board.view.link.link: class TicketLinkReader.

UNREACHABLE_LINE: ClassVar[str] = "The Git host {adapter} could not be read: the pull request cells are unknown."

def __init__(self, root: Path, host: Optional[GitHostAdapter], plain_git: bool, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None

async def links(self, tickets: Sequence[str]) -> Tuple[Dict[str, BoardLink], List[str]]
- Returns one BoardLink per ticket id given, and the warnings.
- It reads the worktrees with git worktree list --porcelain and the local branches with git for-each-ref --format=%(refname:short) refs/heads/, through GitProcess in root.
- A ticket's branch is the first branch whose BranchTicket().of_branch(name) is the ticket, preferring a branch that has a worktree.
- The worktree is os.path.relpath(worktree, root) written with /. The main checkout is never a ticket's worktree.
- A ticket with no branch gets BoardLink(), with cell NONE.
- With plain_git, a ticket with a branch gets cell PLAIN_GIT and its branch, and the host is never called.
- With host None and not plain_git, the cell is NONE, with branch and worktree.
- Otherwise host.find_pull_request(branch):
  - A PullRequest gives cell FOUND with pull_request=number, and checks_failed = the CheckRuns of host.check_status(pr.head) in CheckState.FAILURE, or 0 when that is a Degradation.
  - None gives NONE.
  - A Degradation gives UNKNOWN.
  - Any SEGitHostError gives UNKNOWN for that ticket and every later one, with no further host call, and one warning UNREACHABLE_LINE.format(adapter=host.ID), logged at WARNING.
- An SEGitError, for no repository, gives no branches and no worktrees, logged at WARNING. links() raises nothing.
- Nothing is written.

The no-dictionary change, asked by the person: a publicly exposed method never returns a raw dictionary (`Dict[...]`, `Mapping[...]`, nor a tuple holding one); it returns a Pydantic model. `links` now returns a `LinkReading`, one `LinkEntry` per ticket id in their order, and its warnings. Change the tests of `tests/module/board/view/link/test_link.py` to read a link with `link_of` and the warnings with `.warnings`, keeping every case they check now. Where this differs from the interface above, the no-dictionary change wins. Change no other file (TKT-19).

The models and signatures of the no-dictionary change:
Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).

Every model has model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode="before") named validate_&lt;field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.
- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).
- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.
- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.

2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.
- entries: List[StateEntry] = []; None becomes [].
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.
- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.
- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.
- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.

3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.
- roadmap_id: str, required, validated as StateEntry.roadmap_id is.
- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.
- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.

4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.
- entries: List[LinkEntry] = []; None becomes [].
- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.
- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.
- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.

5. The readers and the builder use them (hscaffold.module.board.view):
- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.
- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.
- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).
- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.
- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.

### <a id="k05"></a>K05: Tests of the --sync refresh of the board cache

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/board/view/sync/test_sync.py`
- `tests/module/board/view/sync/stand_in_tool.py`

**Done when:** `uv run pytest tests/module/board/view/sync -n 2` collects the tests and fails only because `hscaffold.module.board.view.sync.sync` does not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `BoardSync`, which reads the cards of the project-management tool (`list_items`) and writes them into the untracked board cache. With `--sync`, it is the one thing `hscaffold board` writes. The interface is pinned in `interface`. The pages are:
- UC-F6-03, flow 3 and error flow 3a: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md
- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md
- The project-management tool interface (`list_items`): docs/technical/interfaces/pm-tool.md

`stand_in_tool.py` holds one `ProjectToolAdapter` subclass that answers `list_items` from given items or raises a given `SEProjectToolError`. Read `tests/module/board/move/stand_in_tool.py` for the abstract methods; you may subclass it instead of writing them again. Use a real Git folder in tmp_path for `BoardCacheFile`.

Cover these cases:
- the fresh cache holds one entry per item with its column and closed flag, and keeps the old pending moves;
- it is written to `<git-dir>/hscaffold/board-items.json`, and `git status --porcelain` stays unchanged;
- an unreachable tool gives `None`, leaves the old cache file untouched and raises nothing;
- an unwritable cache still gives the fresh cache.

Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Existing names it is built on:
- hscaffold.extension.adapter.pm.tool.ProjectToolAdapter: ID; def list_items(self) -> List[BoardItem].
- hscaffold.model.extension.adapter.pm.board.item.item.BoardItem: roadmap_id, kind, title, tool_id, column: Optional[TicketState], closed: bool.
- hscaffold.model.extension.adapter.pm.exception.SEProjectToolError, the family base.
- hscaffold.model.module.board.cache.cache.BoardCache: entries: List[CacheEntry], pending: List[PendingMove].
- hscaffold.model.module.board.cache.entry.entry.CacheEntry: roadmap_id, column, closed.
- hscaffold.module.board.move.cache.cache.BoardCacheFile(root): def path(self) -> Path; def read(self) -> BoardCache; def write(self, cache: BoardCache) -> None, which raises hscaffold.module.board.move.exception.SEBoardMoveCacheUnwritable.

Module hscaffold.module.board.view.sync.sync: class BoardSync.

def __init__(self, adapter: ProjectToolAdapter, cache_file: BoardCacheFile, logger: Optional[Logger] = None) -> None

def sync(self, cache: BoardCache) -> Optional[BoardCache]
- Calls adapter.list_items() once.
- On SEProjectToolError it logs at WARNING with type(error).__name__ and returns None. Nothing is written then.
- Otherwise it builds BoardCache(entries=[CacheEntry(roadmap_id=item.roadmap_id, column=item.column, closed=item.closed) ...], pending=cache.pending), keeping the first item of a roadmap id seen twice.
- It writes the cache with cache_file.write. On SEBoardMoveCacheUnwritable it logs at WARNING and still returns the fresh cache.
- It returns the fresh cache and raises nothing.
- No credential or item content is logged.

### <a id="k06"></a>K06: Tests of the advice lines of the board

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/board/view/advice/test_advice.py`
- `tests/module/board/view/advice/stand_in_rule.py`

**Done when:** `uv run pytest tests/module/board/view/advice -n 2` collects the tests and fails only because `hscaffold.module.board.view.advice.advice` and the board view models do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `BoardAdvice`, the advice lines that end the screen, at most three. The interface is pinned in `interface`. The lines are:
- the Ready tickets the start rule accepts now;
- the In review tickets whose checks failed, each with its pull request;
- the merged tickets whose worktree is still there.

The pages are:
- UC-F6-03, flow 6: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- S-F6-01, the Next block: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- BR-F5-08: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md

`stand_in_rule.py` holds one `StartRule` subclass whose `judge` returns given verdicts.

Cover these cases:
- each line alone;
- the three lines in order;
- an empty line left out;
- one and several ready tickets (it/them);
- a Ready ticket held for another reason left out;
- the review line naming `PR #<n>` (acceptance criterion 7 of TICKET.md);
- never more than three lines.

Coroutines run through `asyncio.run`. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Models it reads, from hscaffold.model.module.board.view:
- .phase.phase.BoardPhaseBlock: roadmap_id, title, tickets: List[BoardTicketLine]; def in_state(self, state: TicketState) -> List[BoardTicketLine].
- .ticket.ticket.BoardTicketLine: roadmap_id, title, state: TicketState, assignee, blocked_by, link: BoardLink.
- .link.link.BoardLink: worktree: Optional[str], branch, pull_request: Optional[int], cell: PullRequestCell, checks_failed: int.
- .enums.PullRequestCell: FOUND="found", NONE, PLAIN_GIT, UNKNOWN.

Existing names it is built on:
- hscaffold.module.ticket.start.rule.rule.StartRule(root, config): PLAN_REASON: ClassVar[str] = "The plan of {ticket} is not approved."; async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict.
- hscaffold.model.module.ticket.start.verdict.verdict.StartVerdict: ticket, state: StartState, reasons: List[str].
- hscaffold.model.module.ticket.start.enums.StartState.READY.
- hscaffold.model.module.ticket.row.row.RoadmapTicketRow.
- hscaffold.model.core.config.harness.config.config.HarnessConfig.

Module hscaffold.module.board.view.advice.advice: class BoardAdvice.

ClassVars:
- READY_LINE: ClassVar[str] = "Ready now: {tickets} (the start rule accepts {pronoun}). Plan with: hscaffold ticket plan {first}"
- REVIEW_LINE: ClassVar[str] = "In review, checks failed: {tickets}"
- MERGED_LINE: ClassVar[str] = "Merged, worktree still there: {count}. Free them with: hscaffold board prune"
- LINES_MAX: ClassVar[int] = 3

def __init__(self, root: Path, config: HarnessConfig, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None
- rule defaults to StartRule(root, config).

async def lines(self, phases: Sequence[BoardPhaseBlock], rows: Mapping[str, RoadmapTicketRow]) -> List[str]
- Ready: for each READY ticket of the phases, in order, that has a row: verdict = await rule.judge(row, [], set()).
  - The ticket is accepted when verdict.state is StartState.READY, or when verdict.reasons == [StartRule.PLAN_REASON.format(ticket=id)].
  - The line is READY_LINE with tickets = ", ".join(accepted ids), pronoun = "it" for one and "them" for several, and first = the first accepted id.
- Review: the IN_REVIEW tickets whose link.cell is FOUND and link.checks_failed > 0. The line is REVIEW_LINE with tickets = "; ".join(f"{id}, PR #{link.pull_request}").
- Merged: the DONE tickets whose link.worktree is not None. The line is MERGED_LINE with count = their number.
- Returns the lines that apply, in the order ready, review, merged, at most LINES_MAX, and raises nothing.

### <a id="k07"></a>K07: Tests of the builder of the phase blocks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/module/board/view/screen/test_screen.py`

**Done when:** `uv run pytest tests/module/board/view/screen -n 2` collects the tests and fails only because `hscaffold.module.board.view.screen.screen` and the board view models do not exist yet. `uv run pytest tests/convention -n 2` passes. After the no-dictionary change, the tests fail only because the models it names do not exist yet or the readers still return dictionaries.

**Brief:**

Write the tests of `BoardScreenBuilder`, which turns the roadmap's board records, the states, the links and the claims into one block per phase. The interface is pinned in `interface`. The pages are:
- BR-F6-05 (one item per phase, epic and ticket): docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md
- S-F6-01 (phase line, column line, ticket line with its assignee): docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- UC-F6-03, alternative flow A2 (`--phase <id>`): docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md

Cover these cases:
- the phases in record order, each with its tickets;
- epics left out of the lines;
- a ticket with no state is backlog;
- an assignee from a live claim, none from a released claim;
- blocked_by keeping only the prerequisites not done;
- a missing link is `BoardLink()`;
- a phase filter keeping one phase;
- an unknown phase giving an empty list.

Build real `BoardRecord`, `ClaimRegister` and `ClaimRecord` models. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Models it builds, from hscaffold.model.module.board.view. All are frozen, forbid extra keys and have kebab-case aliases:
- .link.link.BoardLink: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=PullRequestCell.NONE, checks_failed: int=0.
- .ticket.ticket.BoardTicketLine: roadmap_id: str, title: str, state: TicketState, assignee: Optional[str]=None, blocked_by: List[str]=[], link: BoardLink=BoardLink().
- .phase.phase.BoardPhaseBlock: roadmap_id: str (P&lt;n>), title: str, tickets: List[BoardTicketLine]=[].

Existing names it is built on:
- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind: BoardItemKind (PHASE, EPIC, TICKET), title, parent, blocked_by: List[str], milestone. BoardOutline gives a ticket the milestone f"P{n}".
- hscaffold.model.module.board.claim.register.register.ClaimRegister: claims: List[ClaimRecord].
- hscaffold.model.module.board.claim.record.record.ClaimRecord: ticket, person, release_reason: Optional[ClaimReleaseReason].
- hscaffold.model.extension.adapter.pm.enums.TicketState.

Module hscaffold.module.board.view.screen.screen: class BoardScreenBuilder.

def __init__(self, logger: Optional[Logger] = None) -> None

def phases(self, records: Sequence[BoardRecord], states: Mapping[str, TicketState], links: Mapping[str, BoardLink], claims: ClaimRegister, phase: Optional[str] = None) -> List[BoardPhaseBlock]
- One block per PHASE record, in record order, with BoardPhaseBlock(roadmap_id=record.roadmap_id, title=record.title).
- Its tickets are the TICKET records whose milestone is the phase id, in record order.
- Each line is BoardTicketLine with:
  - roadmap_id, title and state = states.get(id, TicketState.BACKLOG);
  - assignee = the person of the first claim whose ticket is the id and whose release_reason is None, else None;
  - blocked_by = the record's blocked_by whose state in states is not DONE;
  - link = links.get(id, BoardLink()).
- With phase set, only the block of that id is returned, or [] when no phase has it.
- It raises nothing and writes nothing.

The no-dictionary change, asked by the person: a publicly exposed method never returns a raw dictionary (`Dict[...]`, `Mapping[...]`, nor a tuple holding one); it returns a Pydantic model. `BoardScreenBuilder.phases` now takes a `BoardStates` and a `LinkReading`. Change the tests of `tests/module/board/view/screen/test_screen.py` to build them from `StateEntry` and `LinkEntry`, never a dictionary, keeping every case, the default BACKLOG state and the empty link included. Where this differs from the interface above, the no-dictionary change wins. Change no other file (TKT-19).

The models and signatures of the no-dictionary change:
Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).

Every model has model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode="before") named validate_&lt;field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.
- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).
- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.
- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.

2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.
- entries: List[StateEntry] = []; None becomes [].
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.
- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.
- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.
- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.

3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.
- roadmap_id: str, required, validated as StateEntry.roadmap_id is.
- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.
- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.

4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.
- entries: List[LinkEntry] = []; None becomes [].
- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.
- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.
- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.

5. The readers and the builder use them (hscaffold.module.board.view):
- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.
- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.
- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).
- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.
- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.

### <a id="k08"></a>K08: Tests of the board flow: build, sync, degrade and print

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/board/view/view/conftest.py`
- `tests/module/board/view/view/helpers.py`
- `tests/module/board/view/view/stand_in_host.py`
- `tests/module/board/view/view/stand_in_tool.py`
- `tests/module/board/view/view/test_show.py`
- `tests/module/board/view/view/test_degraded.py`

**Done when:** `uv run pytest tests/module/board/view/view -n 2` collects the tests and fails only because `hscaffold.module.board.view.view` and what it uses do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `BoardView`, the flow of `hscaffold board`. It loads `harness.yaml`, reads the roadmap, the cache and the claims, syncs when asked, reads the links, builds the screen and the advice, and prints the screen or its JSON. The interface is pinned in `interface`. These tests carry the acceptance criteria 1, 4, 5, 6, 8, 9 and 10 of docs/tickets/T6.03/TICKET.md, and the Loading and Error states of the screen.

The pages are:
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md
- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md
- REQ-T04-06: docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md
- REQ-T09-03: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md
- The performance budget, NFR-PERF-06: docs/specs/05-non-functional/performance.md

The fixtures:
- `conftest.py` builds a real Git repository in tmp_path with a `harness.yaml`, as in `tests/module/board/move/conftest.py`.
- It writes a sample roadmap: phase pages under the roadmap phases folder and the ticket graph, which `BoardOutline` and `Roadmap` read.
- It can also write a board cache, claims and ticket folders.
- `stand_in_host.py` and `stand_in_tool.py` each hold one stand-in adapter class, given to the constructor. The tool can fail `list_items` with an `SEProjectToolError`.
- The console is `TerminalConsole(ModeProbe(environment={}, stdout=io.StringIO(), plain=True))`.

Cover these cases:
- each ticket under its column, with each phase's counts;
- no tool gives the no-tool line, columns from the files and the cache ignored;
- `--sync` prints `Syncing the board with <tool>...` and the screen is live;
- `--sync` with the tool down gives the cached screen, a warning giving the age (set the cache file's mtime two days back) and exit 0;
- the Git host down gives `PR unknown` and a warning naming the adapter;
- plain Git gives `PR none (plain Git), branch <b>`;
- no phase page gives the empty line and exit 0;
- a malformed roadmap gives the error line and exit 1;
- an unknown `--phase` gives exit 2;
- `--phase` keeps one phase;
- `--json` prints the kebab-case JSON of `BoardScreen`;
- without `--sync`, `list_items` is never called;
- `git status --porcelain` is unchanged after every run;
- `entry` with a subcommand does nothing and does not call `leave`, and `entry` with none calls `leave(0)`.

Coroutines run through `asyncio.run`. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Models, in hscaffold.model.module.board.view:
- .enums: BoardDataSource CACHE="cache", FILES="files", LIVE="live"; PullRequestCell FOUND="found", NONE="none", PLAIN_GIT="plain-git", UNKNOWN="unknown".
- .screen.screen.BoardScreen: project: str, tool: Optional[str]=None, source: BoardDataSource=FILES, data_age_s: Optional[int]=None, tool_unread: bool=False, phases: List[BoardPhaseBlock]=[], warnings: List[str]=[], advice: List[str]=[] (at most 3).
- .phase.phase.BoardPhaseBlock, .ticket.ticket.BoardTicketLine and .link.link.BoardLink: as named in the classes below.

Collaborators it uses, each in its own module:
- hscaffold.module.board.view.state.state.TicketStateReader(root, config): async states(records, cache) -> Dict[str, TicketState].
- hscaffold.module.board.view.link.link.TicketLinkReader(root, host: Optional[GitHostAdapter], plain_git: bool): async links(tickets) -> Tuple[Dict[str, BoardLink], List[str]]. Its warning is "The Git host {adapter} could not be read: the pull request cells are unknown."
- hscaffold.module.board.view.sync.sync.BoardSync(adapter, cache_file): sync(cache) -> Optional[BoardCache], None when the tool cannot be read.
- hscaffold.module.board.view.advice.advice.BoardAdvice(root, config, rule): async lines(phases, rows) -> List[str].
- hscaffold.module.board.view.screen.screen.BoardScreenBuilder(): phases(records, states, links, claims, phase) -> List[BoardPhaseBlock].
- hscaffold.core.terminal.output.view.board.board.BoardScreenView(console): display(screen). Its lines: NO_TOOL_LINE "No project-management tool is configured. Columns are computed from the files.", EMPTY_LINE "The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create.", TOOL_UNREAD_LINE "{tool} could not be read. Showing the cache, {age} old.", age "2 days" for 172800 s, PLAIN_GIT_CELL "PR none (plain Git), branch {branch}" and UNKNOWN_CELL "PR unknown".
- Existing: hscaffold.module.board.flow.BoardFlow(root, console) with harness() -> HarnessConfig, which raises SEBoardConfigRefused or SEBoardModuleOff; hscaffold.module.board.board.outline.outline.BoardOutline(root) with records() -> List[BoardRecord], which raises SEBoardCreationRoadmapMissing or SEBoardCreationRoadmapMalformed (hscaffold.module.board.board.exception), and with .roadmap.rows() -> List[RoadmapTicketRow]; hscaffold.module.board.move.cache.cache.BoardCacheFile(root); hscaffold.module.board.claim.file.file.ClaimFile(root).read() -> ClaimRegister; hscaffold.module.board.column.column.BoardColumn().mapping(config); hscaffold.extension.adapter.lookup.lookup.AdapterLookup with project_tool(config, mapping) and git_host(config), which raise SERegistryError; hscaffold.core.exception.enums.ExitCode SUCCESS=0, FAILURE=1, USAGE=2; hscaffold.model.core.config.pm.enums.ProjectManagementTool.NONE; hscaffold.model.core.config.git.enums.GitHost.PLAIN.

Module hscaffold.module.board.view.view: class BoardView(BoardFlow).

ClassVars:
- SYNC_LINE: ClassVar[str] = "Syncing the board with {tool}..."
- ERROR_LINE: ClassVar[str] = "The board cannot be read: no cache, no tool and no roadmap."
- PHASE_LINE: ClassVar[str] = "No phase {phase} in the roadmap."

def __init__(self, root: Path, plain: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, host: Optional[GitHostAdapter] = None, cache_file: Optional[BoardCacheFile] = None, outline: Optional[BoardOutline] = None, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None
- console defaults to TerminalConsole(ModeProbe(plain=plain)).
- adapter and host default to None: built from harness.yaml only when needed.
- cache_file defaults to BoardCacheFile(root), outline to BoardOutline(root), and rule to None (BoardAdvice's default).

def entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None
- When subcommand is not None, it logs at DEBUG and returns without calling leave.
- Otherwise it calls leave(int(asyncio.run(self.show(sync, phase, as_json)))).

async def show(self, sync: bool = False, phase: Optional[str] = None, as_json: bool = False) -> ExitCode
1. config = self.harness(). Its exceptions propagate, as in the other board commands.
2. records = self.outline.records().
   - SEBoardCreationRoadmapMissing: display BoardScreen(project=config.project.name, tool=...) with no phases, which prints the empty line, and return SUCCESS.
   - SEBoardCreationRoadmapMalformed: console.line(LineKind.FAILED, ERROR_LINE), then console.line(LineKind.INFORMATION, error.cause), and return FAILURE.
3. Tool:
   - When config.project_management.tool is ProjectManagementTool.NONE: tool=None, cache=BoardCache(), source FILES, and the cache file is never read.
   - Otherwise: tool = config.project_management.tool.value, cache = cache_file.read(), source CACHE when it has entries, else FILES. data_age_s = the whole seconds between now (UTC) and the cache file's mtime, None when the file is missing.
   - With sync: console.line(LineKind.RUNNING, SYNC_LINE.format(tool=tool)); adapter = self.adapter or AdapterLookup().project_tool(config, BoardColumn().mapping(config)). An SERegistryError gives tool_unread=True and its cause as a warning. fresh = BoardSync(adapter, cache_file).sync(cache): None gives tool_unread=True and the cache kept; otherwise cache=fresh, source LIVE and data_age_s None.
   - Without sync, the tool is never built or called.
4. states = await TicketStateReader(root, config).states(records, cache).
5. Host: plain_git = config.git.host is GitHost.PLAIN. host = self.host, or None when plain_git, or AdapterLookup().git_host(config). An SERegistryError gives a warning and host None. Then links, warnings = await TicketLinkReader(root, host, plain_git).links(the ticket ids).
6. claims = ClaimFile(root).read(). An error of hscaffold.module.board.claim.exception gives ClaimRegister(), logged at WARNING.
7. phases = BoardScreenBuilder().phases(records, states, links, claims, phase). When phase is given and phases is empty: console.line(LineKind.REFUSED, PHASE_LINE.format(phase=phase)), return USAGE.
8. advice = await BoardAdvice(root, config, self.rule).lines(phases, {row.id: row for row in self.outline.roadmap.rows()}).
9. screen = BoardScreen(project=config.project.name, tool=tool, source=source, data_age_s=data_age_s, tool_unread=tool_unread, phases=phases, warnings=warnings, advice=advice).
10. With as_json: console.write(json.dumps(screen.model_dump(mode="json", by_alias=True), indent=2, sort_keys=True)). Otherwise BoardScreenView(self.console).display(screen). Return SUCCESS.

No tracked file is ever written. The only write is the cache of step 3, in the Git folder.

### <a id="k09"></a>K09: Tests of the hscaffold board command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/command/board/show/test_show.py`

**Done when:** `uv run pytest tests/command/board/show -n 2` collects the tests and fails only because `hscaffold.command.board.show.show` does not exist yet. `uv run pytest tests/command/board -n 2` still passes its existing tests. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `ShowCommand`. With `BoardCommand`, it makes `hscaffold board` (no subcommand) show the board with the options `--sync`, `--plain`, `--phase <id>` and `--json`, while `hscaffold board branches`, `prune`, `create` and `publish` keep working. The interface is pinned in `interface`. The pages are:
- UC-F6-03 (`hscaffold board [--sync] [--plain] [--phase <id>] [--json]`): docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- REQ-T09-03: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md
- The repository layout: docs/specs/03-technical/repository-layout.md

Use the `repository` and `invoke` fixtures of `tests/command/board/conftest.py`, which apply to this sub-folder, with a `harness.yaml` (tool `none`, plain Git) and a small roadmap written into the repository.

Cover these cases:
- `board` with no argument exits 0 and prints the board header and its tickets;
- `board --plain` and `NO_COLOR=1` print no ESC byte (acceptance criteria 2 and 3 of TICKET.md);
- `board --json` prints JSON;
- `board --help` lists the four options and still lists `branches` and `prune`;
- `board branches` does not print the board;
- `git status --porcelain` is unchanged after `board`;
- the help texts are written.

Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Existing names it is built on:
- hscaffold.command.lifecycle.lifecycle.LifecycleCommand: NAME, HELP; _roots() -> ScopeRoots(project, home); callback() -> Callable[..., None]; register(app: typer.Typer) -> None.
- hscaffold.command.board.board.BoardCommand: NAME = "board"; HELP; register(app).

Collaborator it calls: hscaffold.module.board.view.view.BoardView(root: Path, plain: bool = False, ...) with def entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None. entry shows the board and calls leave(code) only when subcommand is None.

Module hscaffold.command.board.show.show: class ShowCommand(LifecycleCommand). It holds no logic: no branch, loop, try, with or comprehension.

ClassVars:
- NAME: ClassVar[str] = "board"
- HELP: ClassVar[str] = "Show the board: per phase, each ticket under its column, with its worktree and pull request."
- SYNC_HELP: ClassVar[str] = "Recompute the columns from the project-management tool first, and refresh the local cache."
- PLAIN_HELP: ClassVar[str] = "Print plain text, with no colour, icon or box drawing."
- PHASE_HELP: ClassVar[str] = "Show only this phase, such as P6."
- JSON_HELP: ClassVar[str] = "Print the board as JSON for a script."

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def callback(self) -> Callable[..., None]: returns self.show.
- def register(self, app: typer.Typer) -> None: app.callback(invoke_without_command=True, help=self.HELP)(self.show), on the board group.
- def show(self, ctx: typer.Context, sync: Annotated[bool, typer.Option("--sync", help=ShowCommand.SYNC_HELP)] = False, plain: Annotated[bool, typer.Option("--plain", help=ShowCommand.PLAIN_HELP)] = False, phase: Annotated[Optional[str], typer.Option("--phase", help=ShowCommand.PHASE_HELP)] = None, as_json: Annotated[bool, typer.Option("--json", help=ShowCommand.JSON_HELP)] = False) -> None. Its body is a debug log, then BoardView(self._roots().project, plain).entry(ctx.invoked_subcommand, ctx.exit, sync, phase, as_json).

hscaffold.command.board.board.BoardCommand changes:
- It gains the attribute show (ShowCommand), built in __init__.
- register builds the group with typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=False) and calls self.show.register(group) before the other commands.
- HELP becomes "Show the board, give each branch its verdict, and delete the ones that are done."
- Everything else is unchanged.

### <a id="k10"></a>K10: Board view models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K12](#k12), [K13](#k13), [K15](#k15), [K16](#k16), [K19](#k19), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/view/__init__.py`
- `src/hscaffold/model/module/board/view/enums.py`
- `src/hscaffold/model/module/board/view/link/__init__.py`
- `src/hscaffold/model/module/board/view/link/link.py`
- `src/hscaffold/model/module/board/view/link/exception/__init__.py`
- `src/hscaffold/model/module/board/view/link/exception/board_link_exceptions.py`
- `src/hscaffold/model/module/board/view/ticket/__init__.py`
- `src/hscaffold/model/module/board/view/ticket/ticket.py`
- `src/hscaffold/model/module/board/view/ticket/exception/__init__.py`
- `src/hscaffold/model/module/board/view/ticket/exception/board_ticket_line_exceptions.py`
- `src/hscaffold/model/module/board/view/phase/__init__.py`
- `src/hscaffold/model/module/board/view/phase/phase.py`
- `src/hscaffold/model/module/board/view/phase/exception/__init__.py`
- `src/hscaffold/model/module/board/view/phase/exception/board_phase_block_exceptions.py`
- `src/hscaffold/model/module/board/view/screen/__init__.py`
- `src/hscaffold/model/module/board/view/screen/screen.py`
- `src/hscaffold/model/module/board/view/screen/exception/__init__.py`
- `src/hscaffold/model/module/board/view/screen/exception/board_screen_exceptions.py`

**Done when:** `uv run pytest tests/model/module/board/view -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/model/module/board/view` and `uv run mypy src/hscaffold` print no error.

**Brief:**

Write the Pydantic models of the board screen, exactly as `interface` pins them and as K01's tests in `tests/model/module/board/view/` check them. They follow AGENT.md, Pydantic models, Exceptions, Data and enums, File shape and Docstrings. Model the files on `src/hscaffold/model/module/board/record/record.py` and `cache/entry/entry.py`: Google docstrings, `Attributes:` listing every field and ClassVar, and messages through the `exception-and-log-messages` skill. Models never log and import only `hscaffold.model` and `hscaffold.core.exception`.

The pages are:
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md
- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md
- The repository layout: docs/specs/03-technical/repository-layout.md

Change no test. A test that seems wrong goes back to its owner (TKT-19).

Interface (the tests and the code meet on it): Package hscaffold.model.module.board.view. These are Pydantic v2 models, never dataclasses, and they import only hscaffold.model and hscaffold.core.exception.

Every model:
- has model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True);
- gives every field a Field(description=...) and a @field_validator(..., mode="before") named validate_&lt;field> that raises the field's own exception;
- turns None into the field's default, refuses a bool where an int is expected, strips strings and refuses empty ones.

Every exception subclasses its model's base exception, which subclasses SEInvalidModelException of hscaffold.core.exception.base_exceptions. It is raised with (cause: str, action: str), as SEBoardRegisterInvalidUrl(f"Invalid url: {value!r}.", "Must be a non-empty string.") is. Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

1. hscaffold.model.module.board.view.enums
- @unique class BoardDataSource(StrEnum): CACHE = "cache", FILES = "files", LIVE = "live".
- @unique class PullRequestCell(StrEnum): FOUND = "found", NONE = "none", PLAIN_GIT = "plain-git", UNKNOWN = "unknown".

2. hscaffold.model.module.board.view.link.link: class BoardLink(BaseModel), the worktree and pull request of one ticket.
- CHECKS_FAILED_MIN: ClassVar[int] = 0
- PULL_REQUEST_MIN: ClassVar[int] = 1
- worktree: Optional[str] = None: the worktree folder, relative to the project root, written with /.
- branch: Optional[str] = None
- pull_request: Optional[int] = None: the number, at least PULL_REQUEST_MIN.
- cell: PullRequestCell = PullRequestCell.NONE: a member or its exact value.
- checks_failed: int = 0: at least CHECKS_FAILED_MIN.
- @model_validator(mode="after") validate_cell raises SEBoardLinkCellMismatch when FOUND has no pull_request, when another cell has a pull_request, or when PLAIN_GIT has no branch.
- hscaffold.model.module.board.view.link.exception, file board_link_exceptions.py: SEInvalidBoardLinkException first, then SEBoardLinkCellMismatch, SEBoardLinkInvalidBranch, SEBoardLinkInvalidCell, SEBoardLinkInvalidChecksFailed, SEBoardLinkInvalidPullRequest, SEBoardLinkInvalidWorktree.

3. hscaffold.model.module.board.view.ticket.ticket: class BoardTicketLine(BaseModel), one ticket of the screen.
- TICKET_ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
- REQUIRED: ClassVar[Dict[str, str]] = {"roadmap_id": "roadmap-id", "title": "title", "state": "state"}. A @model_validator(mode="before") validate_required sets a missing required field to None, so that its own validator refuses it.
- roadmap_id: str: matches TICKET_ID_PATTERN.
- title: str
- state: TicketState, from hscaffold.model.extension.adapter.pm.enums: a member or its exact value.
- assignee: Optional[str] = None
- blocked_by: List[str] = []: ticket ids, each matching TICKET_ID_PATTERN.
- link: BoardLink = BoardLink(): a BoardLink or its mapping.
- hscaffold.model.module.board.view.ticket.exception, file board_ticket_line_exceptions.py: SEInvalidBoardTicketLineException first, then SEBoardTicketLineInvalidAssignee, SEBoardTicketLineInvalidBlockedBy, SEBoardTicketLineInvalidLink, SEBoardTicketLineInvalidRoadmapId, SEBoardTicketLineInvalidState, SEBoardTicketLineInvalidTitle.

4. hscaffold.model.module.board.view.phase.phase: class BoardPhaseBlock(BaseModel), one phase block.
- PHASE_ID_PATTERN: ClassVar[str] = r"^P\d+$"
- REQUIRED: ClassVar[Dict[str, str]] = {"roadmap_id": "roadmap-id", "title": "title"}
- COLUMN_ORDER: ClassVar[List[TicketState]] = [TicketState.DONE, TicketState.RUNNING, TicketState.IN_REVIEW, TicketState.PLANNED, TicketState.READY, TicketState.BACKLOG]
- roadmap_id: str: matches PHASE_ID_PATTERN.
- title: str
- tickets: List[BoardTicketLine] = []: lines or their mappings.
- @model_validator(mode="after") validate_tickets raises SEBoardPhaseBlockDuplicateTicket when two lines share a roadmap_id.
- def in_state(self, state: TicketState) -> List[BoardTicketLine]: the lines in that state, in their order.
- def columns(self) -> List[TicketState]: COLUMN_ORDER, keeping only the states that hold a line.
- @property def done_count(self) -> int: the lines in DONE.
- @property def ticket_count(self) -> int: every line.
- hscaffold.model.module.board.view.phase.exception, file board_phase_block_exceptions.py: SEInvalidBoardPhaseBlockException first, then SEBoardPhaseBlockDuplicateTicket, SEBoardPhaseBlockInvalidRoadmapId, SEBoardPhaseBlockInvalidTickets, SEBoardPhaseBlockInvalidTitle.

5. hscaffold.model.module.board.view.screen.screen: class BoardScreen(BaseModel), the whole board screen. It is also the --json document.
- ADVICE_MAX: ClassVar[int] = 3
- DATA_AGE_S_MIN: ClassVar[int] = 0
- REQUIRED: ClassVar[Dict[str, str]] = {"project": "project"}
- project: str
- tool: Optional[str] = None: the configured project-management tool value, None when no tool.
- source: BoardDataSource = BoardDataSource.FILES
- data_age_s: Optional[int] = None: the age of the cached columns in whole seconds, at least DATA_AGE_S_MIN.
- tool_unread: bool = False: True when --sync could not read the tool.
- phases: List[BoardPhaseBlock] = []
- warnings: List[str] = []: each stripped and non-empty.
- advice: List[str] = []: each stripped and non-empty, at most ADVICE_MAX.
- @model_validator(mode="after") validate_phases raises SEBoardScreenDuplicatePhase when two phases share a roadmap_id.
- def count(self, state: TicketState) -> int: the lines in that state across every phase.
- hscaffold.model.module.board.view.screen.exception, file board_screen_exceptions.py: SEInvalidBoardScreenException first, then SEBoardScreenDuplicatePhase, SEBoardScreenInvalidAdvice, SEBoardScreenInvalidDataAge, SEBoardScreenInvalidPhases, SEBoardScreenInvalidProject, SEBoardScreenInvalidSource, SEBoardScreenInvalidTool, SEBoardScreenInvalidToolUnread, SEBoardScreenInvalidWarnings.

model_dump(mode="json", by_alias=True) gives kebab-case keys: roadmap-id, blocked-by, pull-request, checks-failed, data-age-s, tool-unread.

### <a id="k14"></a>K14: The --sync refresh of the board cache

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/view/sync/__init__.py`
- `src/hscaffold/module/board/view/sync/sync.py`

**Done when:** `uv run pytest tests/module/board/view/sync -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view/sync` and `uv run mypy src/hscaffold` print no error.

**Brief:**

Write `BoardSync`, exactly as `interface` pins it and as K05's tests in `tests/module/board/view/sync/` check it. It reads the cards with `list_items` and rewrites the untracked board cache in the Git folder through `BoardCacheFile`, the only write `hscaffold board --sync` makes (BR-F6-02). A tool that cannot be read gives `None` and changes nothing (UC-F6-03, 3a).

Rules:
- Do not create `src/hscaffold/module/board/view/__init__.py`, which K12 owns.
- Follow AGENT.md: banners, Google docstrings, the logger stored by the class, lazy logs, WARNING on each degraded result, no credential logged.

The pages are:
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md
- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md
- The project-management tool interface: docs/technical/interfaces/pm-tool.md

Change no test (TKT-19).

Interface (the tests and the code meet on it): Existing names it is built on:
- hscaffold.extension.adapter.pm.tool.ProjectToolAdapter: ID; def list_items(self) -> List[BoardItem].
- hscaffold.model.extension.adapter.pm.board.item.item.BoardItem: roadmap_id, kind, title, tool_id, column: Optional[TicketState], closed: bool.
- hscaffold.model.extension.adapter.pm.exception.SEProjectToolError, the family base.
- hscaffold.model.module.board.cache.cache.BoardCache: entries: List[CacheEntry], pending: List[PendingMove].
- hscaffold.model.module.board.cache.entry.entry.CacheEntry: roadmap_id, column, closed.
- hscaffold.module.board.move.cache.cache.BoardCacheFile(root): def path(self) -> Path; def read(self) -> BoardCache; def write(self, cache: BoardCache) -> None, which raises hscaffold.module.board.move.exception.SEBoardMoveCacheUnwritable.

Module hscaffold.module.board.view.sync.sync: class BoardSync.

def __init__(self, adapter: ProjectToolAdapter, cache_file: BoardCacheFile, logger: Optional[Logger] = None) -> None

def sync(self, cache: BoardCache) -> Optional[BoardCache]
- Calls adapter.list_items() once.
- On SEProjectToolError it logs at WARNING with type(error).__name__ and returns None. Nothing is written then.
- Otherwise it builds BoardCache(entries=[CacheEntry(roadmap_id=item.roadmap_id, column=item.column, closed=item.closed) ...], pending=cache.pending), keeping the first item of a roadmap id seen twice.
- It writes the cache with cache_file.write. On SEBoardMoveCacheUnwritable it logs at WARNING and still returns the fresh cache.
- It returns the fresh cache and raises nothing.
- No credential or item content is logged.

### <a id="k11"></a>K11: Board screen view of the terminal kit

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K10](#k10) | [K17](#k17), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/terminal/output/view/board/__init__.py`
- `src/hscaffold/core/terminal/output/view/board/board.py`

**Done when:** `uv run pytest tests/core/terminal -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/core/terminal/output/view/board` and `uv run mypy src/hscaffold` print no error.

**Brief:**

Write `BoardScreenView`, the terminal-kit view that prints a `BoardScreen` as the screen S-F6-01, exactly as `interface` pins it and as K02's tests in `tests/core/terminal/output/view/board/board/` check it.

Rules:
- The column icons, names, words and markers live only here, in `core/terminal/` (REQ-T09-07, criterion 10).
- Plain output holds no ESC byte, no CR, no box drawing and only ASCII (REQ-T09-03).
- Narrow terminals follow REQ-T09-05.
- Print only through `self.console` (its `header`, `line`, `write` and `renderer()`), never `print`.
- Follow AGENT.md: one class, banners, sync before async, Google docstrings, the logger stored by the class, lazy logs and every multi-statement method logging.

The pages are:
- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- REQ-T09-03: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md
- REQ-T09-05: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md
- REQ-T09-07: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md
- D32: docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md

Change no test (TKT-19).

Interface (the tests and the code meet on it): Models it prints. They live in hscaffold.model.module.board.view, are frozen, forbid extra keys and have kebab-case aliases:
- .enums: BoardDataSource(StrEnum) CACHE="cache", FILES="files", LIVE="live"; PullRequestCell(StrEnum) FOUND="found", NONE="none", PLAIN_GIT="plain-git", UNKNOWN="unknown".
- .link.link.BoardLink: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=NONE, checks_failed: int=0. FOUND needs a pull_request, the other cells none, and PLAIN_GIT a branch.
- .ticket.ticket.BoardTicketLine: roadmap_id: str (T&lt;n>.&lt;nn>), title: str, state: TicketState (hscaffold.model.extension.adapter.pm.enums), assignee: Optional[str]=None, blocked_by: List[str]=[], link: BoardLink=BoardLink().
- .phase.phase.BoardPhaseBlock: roadmap_id: str (P&lt;n>), title: str, tickets: List[BoardTicketLine]=[]. COLUMN_ORDER = [DONE, RUNNING, IN_REVIEW, PLANNED, READY, BACKLOG]. def in_state(self, state: TicketState) -> List[BoardTicketLine]; def columns(self) -> List[TicketState] (the non-empty states, in COLUMN_ORDER); @property done_count -> int; @property ticket_count -> int.
- .screen.screen.BoardScreen: project: str, tool: Optional[str]=None, source: BoardDataSource=FILES, data_age_s: Optional[int]=None, tool_unread: bool=False, phases: List[BoardPhaseBlock]=[], warnings: List[str]=[], advice: List[str]=[] (at most ADVICE_MAX=3). def count(self, state: TicketState) -> int.

Module hscaffold.core.terminal.output.view.board.board: class BoardScreenView(TerminalView[BoardScreen]). The base is hscaffold.core.terminal.output.view.view.TerminalView, whose __init__(console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) sets self.console and self.logger.

ClassVars:
- COMMAND: ClassVar[str] = "board"
- WIDE_COLS_MIN: ClassVar[int] = 80
- TITLE_COLS_MAX: ClassVar[int] = 24
- COLUMN_ICONS: ClassVar[Dict[TicketState, str]] = {BACKLOG: "📥", READY: "🟢", PLANNED: "📋", RUNNING: "🔄", IN_REVIEW: "👀", DONE: "🏁"}
- COLUMN_NAMES: ClassVar[Dict[TicketState, str]] = {BACKLOG: "Backlog", READY: "Ready", PLANNED: "Planned", RUNNING: "Running", IN_REVIEW: "In review", DONE: "Done"}
- COLUMN_WORDS: ClassVar[Dict[TicketState, str]] = {BACKLOG: "backlog", READY: "ready", PLANNED: "planned", RUNNING: "running", IN_REVIEW: "review", DONE: "done"}
- COMPACT: ClassVar[FrozenSet[TicketState]] = frozenset({DONE, READY, BACKLOG})
- EMPTY_LINE: ClassVar[str] = "The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create."
- NO_TOOL_LINE: ClassVar[str] = "No project-management tool is configured. Columns are computed from the files."
- TOOL_UNREAD_LINE: ClassVar[str] = "{tool} could not be read. Showing the cache, {age} old."
- TOOL_UNREAD_BARE_LINE: ClassVar[str] = "{tool} could not be read. Showing the cache."
- PLAIN_GIT_CELL: ClassVar[str] = "PR none (plain Git), branch {branch}"
- UNKNOWN_CELL: ClassVar[str] = "PR unknown"

Methods:
- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
- def age_text(self, age_s: int) -> str: under 60 gives f"{age_s} s"; under 3600 gives f"{age_s // 60} min"; under 86400 gives f"{age_s // 3600} h"; otherwise days = age_s // 86400 gives "1 day" when days == 1, else f"{days} days".
- def display(self, shown: BoardScreen) -> None: prints the whole screen through self.console and never through print. It raises nothing.

What display prints, in order. plain = console.probe.is_plain(); width = console.probe.width(); narrow = width is not None and width &lt; WIDE_COLS_MIN.

1. The header, through console.header(COMMAND, title). Plain gives "board: &lt;title>" then a rule of "-". Rich gives "🗂️ board: &lt;title>" then a rule.
   - title = f"{project} roadmap on {tool or 'no tool'}, {freshness}, {count(RUNNING)} running, {count(IN_REVIEW)} in review".
   - freshness is "live" for LIVE, f"synced {age_text(data_age_s)} ago" for CACHE with an age, "cached" for CACHE without one, and "from the files" for FILES.
2. When tool is None: console.line(LineKind.INFORMATION, NO_TOOL_LINE).
3. When tool_unread: console.line(LineKind.WARNING, TOOL_UNREAD_LINE.format(tool=tool, age=age_text(data_age_s))), or TOOL_UNREAD_BARE_LINE.format(tool=tool) when data_age_s is None.
4. Each warning: console.line(LineKind.WARNING, warning).
5. When phases is empty: console.line(LineKind.INFORMATION, EMPTY_LINE). Otherwise, for each phase, one empty line, then the phase line f"{roadmap_id} {title} [done {done_count}/{ticket_count}]". Then, for each state of phase.columns():
   - Plain: the column line f"  {COLUMN_WORDS[s]} ({n})", then one line per ticket, f"    {COLUMN_WORDS[s]} {id} {title}{details}".
   - Rich, state in COMPACT: one line f"  {COLUMN_ICONS[s]} {COLUMN_NAMES[s]} ({n})  " + "  ".join(items). An item is the ticket id, plus f" waits for {' '.join(blocked_by)}" when a BACKLOG ticket has blocked_by.
   - Rich, other states: the line f"  {COLUMN_ICONS[s]} {COLUMN_NAMES[s]} ({n})", then one line per ticket, f"    {id} {title}{details}".
6. Each advice line: one empty line before the first, then console.line(LineKind.NEXT_STEP, line) for each. That gives "💡 next step ...", or "[next] next step ..." in plain.

The details of a ticket line:
- details = "" when there are no parts, else ", " + ", ".join(parts).
- The parts, in order: the assignee when set; the link parts; f"waits for {' '.join(blocked_by)}" for a BACKLOG ticket with blocked_by.
- The link parts: FOUND gives [f"PR #{pull_request}"], plus f"checks: {checks_failed} failed" when checks_failed > 0. PLAIN_GIT gives [PLAIN_GIT_CELL.format(branch=branch)]. UNKNOWN gives [UNKNOWN_CELL], plus f"worktree {worktree}" when set. NONE gives [f"worktree {worktree}"] when set, else [].

Narrow terminals:
- A title wider than TITLE_COLS_MAX columns (console.cell_width) is cut to TITLE_COLS_MAX - 1 columns plus "…" in rich, and to TITLE_COLS_MAX - 3 plus "..." in plain.
- The details move to a second line, f"      {', '.join(parts)}" (six spaces).
- A plain pipe has width None, so it is never narrow.

Indentation is kept. Plain lines go through console.write. Rich lines go through console.renderer().print(rich.text.Text(...), soft_wrap=True): the phase line in ThemeRole.ACCENT and each column lead styled by its state. No line is wider than 100 columns.

### <a id="k12"></a>K12: Ticket states computed from the files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K10](#k10) | [K17](#k17), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/view/__init__.py`
- `src/hscaffold/module/board/view/state/__init__.py`
- `src/hscaffold/module/board/view/state/state.py`
- `src/hscaffold/module/board/view/state/done/__init__.py`
- `src/hscaffold/module/board/view/state/done/done.py`
- `src/hscaffold/module/board/view/state/record/__init__.py`
- `src/hscaffold/module/board/view/state/record/record.py`

**Done when:** `uv run pytest tests/module/board/view/state -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view` and `uv run mypy src/hscaffold` print no error.

**Brief:**

Write `TicketStateReader`, exactly as `interface` pins it and as K03's tests in `tests/module/board/view/state/` check it. It gives each ticket the column the cache holds, or the one the files and the repository give when there is none, as BR-F6-06 says for a project with no tool.

This task also creates `src/hscaffold/module/board/view/__init__.py`, the package of the other view tasks, as an empty file.

Rules:
- Only read: nothing is written (BR-F6-02).
- Follow AGENT.md: banners, sync before async, Google docstrings, the logger stored by the class, lazy logs and every multi-statement method logging.
- Import the start-rule readers; never change them, as `src/hscaffold/module/ticket/start/rule/` is held by T6.10.

The pages are:
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md
- REQ-T04-06: docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md
- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md

Change no test (TKT-19).

Interface (the tests and the code meet on it): Module hscaffold.module.board.view.state.state: class TicketStateReader.

It is built on these existing names:
- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind: BoardItemKind, title, parent, blocked_by: List[str], milestone.
- hscaffold.model.extension.adapter.pm.enums: BoardItemKind.TICKET; TicketState BACKLOG, READY, PLANNED, RUNNING, IN_REVIEW, DONE.
- hscaffold.model.module.board.cache.cache.BoardCache: def state_of(self, roadmap_id: str) -> Optional[TicketState].
- hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch): def finished(self) -> Set[str]; async def merged(self) -> Set[str].
- hscaffold.module.ticket.start.rule.record.record.TicketRunRecord(root): async def started(self, ticket_id: str) -> bool; async def complete(self, ticket_id: str) -> bool.
- hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder): def exists(self) -> bool.
- hscaffold.model.core.config.harness.config.config.HarnessConfig: config.git.development_branch.

TICKETS_FOLDER: ClassVar[str] = "docs/tickets"

def __init__(self, root: Path, config: HarnessConfig, done: Optional[DoneTickets] = None, record: Optional[TicketRunRecord] = None, logger: Optional[Logger] = None) -> None
- done defaults to DoneTickets(root, config.git.development_branch).
- record defaults to TicketRunRecord(root).

async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> Dict[str, TicketState]
- Returns one entry per record of kind BoardItemKind.TICKET, keyed by roadmap_id. Phase and epic records are left out.
- For each ticket: when cache.state_of(id) is not None, that state. Otherwise the first rule that holds:
  1. id in await done.merged() gives DONE.
  2. id in done.finished(), or await record.complete(id), gives IN_REVIEW.
  3. await record.started(id) gives RUNNING.
  4. TicketPlanFile(root / TICKETS_FOLDER / id).exists() gives PLANNED.
  5. Every id of blocked_by in merged | finished gives READY.
  6. Otherwise BACKLOG.
- merged and finished are read once per call.
- Nothing is written, and nothing is raised for a ticket with no folder.
- The caller passes an empty BoardCache() when no project-management tool is configured.

### <a id="k13"></a>K13: Worktree and pull request links of the tickets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K10](#k10) | [K17](#k17), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/view/link/__init__.py`
- `src/hscaffold/module/board/view/link/link.py`

**Done when:** `uv run pytest tests/module/board/view/link -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view/link` and `uv run mypy src/hscaffold` print no error.

**Brief:**

Write `TicketLinkReader`, exactly as `interface` pins it and as K04's tests in `tests/module/board/view/link/` check it. It reads each ticket's branch and worktree through `GitProcess`, and its pull request and failed checks through the Git host adapter.

An unreachable host makes the cells unknown with one warning naming the adapter (UC-F6-03, 4a). Plain Git shows that there is no pull request, and the branch (A5).

Rules:
- Only read.
- No credential or host answer is logged: use `type(error).__name__`.
- Do not create `src/hscaffold/module/board/view/__init__.py`, which K12 owns.
- Follow AGENT.md: banners, sync before async, Google docstrings, the logger stored by the class, lazy logs, WARNING on a degraded result, and every multi-statement method logging.

The pages are:
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- The Git host interface: docs/technical/interfaces/git-host.md
- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md
- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md

Change no test (TKT-19).

Interface (the tests and the code meet on it): Model it returns: hscaffold.model.module.board.view.link.link.BoardLink, frozen, kebab-case aliases.
- Fields: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=PullRequestCell.NONE, checks_failed: int=0.
- FOUND needs a pull_request, the other cells none, and PLAIN_GIT a branch.
- hscaffold.model.module.board.view.enums.PullRequestCell(StrEnum): FOUND="found", NONE="none", PLAIN_GIT="plain-git", UNKNOWN="unknown".

Existing names it is built on:
- hscaffold.extension.adapter.git.host.GitHostAdapter: ID; def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]; def check_status(self, ref: str) -> Union[List[CheckRun], Degradation].
- hscaffold.model.extension.adapter.git.pull.request.request.PullRequest: number, address, head, base, state.
- hscaffold.model.extension.adapter.git.run.check.run.CheckRun: name, state: CheckState.
- hscaffold.model.extension.adapter.git.enums.CheckState.FAILURE.
- The family hscaffold.model.extension.adapter.git.exception.SEGitHostError and its SEGitHostUnreachableError.
- hscaffold.core.git.process.process.GitProcess: await call(args: List[str], folder: Path) -> str, raising hscaffold.core.git.exception.SEGitError.
- hscaffold.module.board.branch.ticket.ticket.BranchTicket: def of_branch(self, name: str) -> Optional[str].

Module hscaffold.module.board.view.link.link: class TicketLinkReader.

UNREACHABLE_LINE: ClassVar[str] = "The Git host {adapter} could not be read: the pull request cells are unknown."

def __init__(self, root: Path, host: Optional[GitHostAdapter], plain_git: bool, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None

async def links(self, tickets: Sequence[str]) -> Tuple[Dict[str, BoardLink], List[str]]
- Returns one BoardLink per ticket id given, and the warnings.
- It reads the worktrees with git worktree list --porcelain and the local branches with git for-each-ref --format=%(refname:short) refs/heads/, through GitProcess in root.
- A ticket's branch is the first branch whose BranchTicket().of_branch(name) is the ticket, preferring a branch that has a worktree.
- The worktree is os.path.relpath(worktree, root) written with /. The main checkout is never a ticket's worktree.
- A ticket with no branch gets BoardLink(), with cell NONE.
- With plain_git, a ticket with a branch gets cell PLAIN_GIT and its branch, and the host is never called.
- With host None and not plain_git, the cell is NONE, with branch and worktree.
- Otherwise host.find_pull_request(branch):
  - A PullRequest gives cell FOUND with pull_request=number, and checks_failed = the CheckRuns of host.check_status(pr.head) in CheckState.FAILURE, or 0 when that is a Degradation.
  - None gives NONE.
  - A Degradation gives UNKNOWN.
  - Any SEGitHostError gives UNKNOWN for that ticket and every later one, with no further host call, and one warning UNREACHABLE_LINE.format(adapter=host.ID), logged at WARNING.
- An SEGitError, for no repository, gives no branches and no worktrees, logged at WARNING. links() raises nothing.
- Nothing is written.

### <a id="k15"></a>K15: Advice lines of the board

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K10](#k10) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/view/advice/__init__.py`
- `src/hscaffold/module/board/view/advice/advice.py`
- `src/hscaffold/module/board/view/advice/limit/__init__.py`
- `src/hscaffold/module/board/view/advice/limit/limit.py`

**Done when:** `uv run pytest tests/module/board/view/advice -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view/advice` and `uv run mypy src/hscaffold` print no error.

**Brief:**

Write `BoardAdvice`, exactly as `interface` pins it and as K06's tests in `tests/module/board/view/advice/` check it. It gives at most three lines:
- the Ready tickets the start rule accepts now (BR-F5-08);
- the In review tickets whose checks failed, each with its pull request;
- the count of merged tickets whose worktree is still there.

Rules:
- Import `StartRule` and never change it: `src/hscaffold/module/ticket/start/rule/rule.py` is held by T6.10.
- Do not create `src/hscaffold/module/board/view/__init__.py`, which K12 owns.
- Follow AGENT.md: banners, sync before async, Google docstrings, the logger stored by the class, lazy logs and every multi-statement method logging.

The pages are:
- UC-F6-03, flow 6: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- BR-F5-08: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md

Change no test (TKT-19).

Interface (the tests and the code meet on it): Models it reads, from hscaffold.model.module.board.view:
- .phase.phase.BoardPhaseBlock: roadmap_id, title, tickets: List[BoardTicketLine]; def in_state(self, state: TicketState) -> List[BoardTicketLine].
- .ticket.ticket.BoardTicketLine: roadmap_id, title, state: TicketState, assignee, blocked_by, link: BoardLink.
- .link.link.BoardLink: worktree: Optional[str], branch, pull_request: Optional[int], cell: PullRequestCell, checks_failed: int.
- .enums.PullRequestCell: FOUND="found", NONE, PLAIN_GIT, UNKNOWN.

Existing names it is built on:
- hscaffold.module.ticket.start.rule.rule.StartRule(root, config): PLAN_REASON: ClassVar[str] = "The plan of {ticket} is not approved."; async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict.
- hscaffold.model.module.ticket.start.verdict.verdict.StartVerdict: ticket, state: StartState, reasons: List[str].
- hscaffold.model.module.ticket.start.enums.StartState.READY.
- hscaffold.model.module.ticket.row.row.RoadmapTicketRow.
- hscaffold.model.core.config.harness.config.config.HarnessConfig.

Module hscaffold.module.board.view.advice.advice: class BoardAdvice.

ClassVars:
- READY_LINE: ClassVar[str] = "Ready now: {tickets} (the start rule accepts {pronoun}). Plan with: hscaffold ticket plan {first}"
- REVIEW_LINE: ClassVar[str] = "In review, checks failed: {tickets}"
- MERGED_LINE: ClassVar[str] = "Merged, worktree still there: {count}. Free them with: hscaffold board prune"
- LINES_MAX: ClassVar[int] = 3

def __init__(self, root: Path, config: HarnessConfig, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None
- rule defaults to StartRule(root, config).

async def lines(self, phases: Sequence[BoardPhaseBlock], rows: Mapping[str, RoadmapTicketRow]) -> List[str]
- Ready: for each READY ticket of the phases, in order, that has a row: verdict = await rule.judge(row, [], set()).
  - The ticket is accepted when verdict.state is StartState.READY, or when verdict.reasons == [StartRule.PLAN_REASON.format(ticket=id)].
  - The line is READY_LINE with tickets = ", ".join(accepted ids), pronoun = "it" for one and "them" for several, and first = the first accepted id.
- Review: the IN_REVIEW tickets whose link.cell is FOUND and link.checks_failed > 0. The line is REVIEW_LINE with tickets = "; ".join(f"{id}, PR #{link.pull_request}").
- Merged: the DONE tickets whose link.worktree is not None. The line is MERGED_LINE with count = their number.
- Returns the lines that apply, in the order ready, review, merged, at most LINES_MAX, and raises nothing.

### <a id="k16"></a>K16: Builder of the phase blocks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K10](#k10) | [K17](#k17), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/view/screen/__init__.py`
- `src/hscaffold/module/board/view/screen/screen.py`

**Done when:** `uv run pytest tests/module/board/view/screen -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view/screen` and `uv run mypy src/hscaffold` print no error.

**Brief:**

Write `BoardScreenBuilder`, exactly as `interface` pins it and as K07's tests in `tests/module/board/view/screen/` check it. It builds one block per phase from the roadmap's board records (BR-F6-05). Each ticket gets its state, its link, its live claim's person as assignee and its prerequisites that are not done, and the builder applies `--phase`.

Rules:
- Do not create `src/hscaffold/module/board/view/__init__.py`, which K12 owns.
- Follow AGENT.md: banners, Google docstrings, the logger stored by the class, lazy logs and every multi-statement method logging.

The pages are:
- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md
- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md

Change no test (TKT-19).

Interface (the tests and the code meet on it): Models it builds, from hscaffold.model.module.board.view. All are frozen, forbid extra keys and have kebab-case aliases:
- .link.link.BoardLink: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=PullRequestCell.NONE, checks_failed: int=0.
- .ticket.ticket.BoardTicketLine: roadmap_id: str, title: str, state: TicketState, assignee: Optional[str]=None, blocked_by: List[str]=[], link: BoardLink=BoardLink().
- .phase.phase.BoardPhaseBlock: roadmap_id: str (P&lt;n>), title: str, tickets: List[BoardTicketLine]=[].

Existing names it is built on:
- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind: BoardItemKind (PHASE, EPIC, TICKET), title, parent, blocked_by: List[str], milestone. BoardOutline gives a ticket the milestone f"P{n}".
- hscaffold.model.module.board.claim.register.register.ClaimRegister: claims: List[ClaimRecord].
- hscaffold.model.module.board.claim.record.record.ClaimRecord: ticket, person, release_reason: Optional[ClaimReleaseReason].
- hscaffold.model.extension.adapter.pm.enums.TicketState.

Module hscaffold.module.board.view.screen.screen: class BoardScreenBuilder.

def __init__(self, logger: Optional[Logger] = None) -> None

def phases(self, records: Sequence[BoardRecord], states: Mapping[str, TicketState], links: Mapping[str, BoardLink], claims: ClaimRegister, phase: Optional[str] = None) -> List[BoardPhaseBlock]
- One block per PHASE record, in record order, with BoardPhaseBlock(roadmap_id=record.roadmap_id, title=record.title).
- Its tickets are the TICKET records whose milestone is the phase id, in record order.
- Each line is BoardTicketLine with:
  - roadmap_id, title and state = states.get(id, TicketState.BACKLOG);
  - assignee = the person of the first claim whose ticket is the id and whose release_reason is None, else None;
  - blocked_by = the record's blocked_by whose state in states is not DONE;
  - link = links.get(id, BoardLink()).
- With phase set, only the block of that id is returned, or [] when no phase has it.
- It raises nothing and writes nothing.

### <a id="k17"></a>K17: The board flow behind hscaffold board

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K08](#k08), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | [K18](#k18), [K19](#k19), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/view/view.py`

**Done when:** `uv run pytest tests/module/board -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view` and `uv run mypy src/hscaffold` print no error.

**Brief:**

Write `BoardView(BoardFlow)`, exactly as `interface` pins it and as K08's tests in `tests/module/board/view/view/` check it. It ties the pieces together:
1. harness.yaml;
2. the roadmap's records (empty gives the Empty state and exit 0; malformed gives the Error state and exit 1);
3. the cache with its age;
4. with `--sync` only, the `Syncing the board with <tool>...` line and `BoardSync` (a failure keeps the cache and warns with its age, still exit 0);
5. the states, the links, the claims, the phase blocks with `--phase` (unknown gives exit 2) and the advice;
6. the `BoardScreen`, printed by `BoardScreenView` or as JSON with `--json`.

`entry` lets the command, which holds no logic, run it only when no subcommand is invoked.

Rules:
- Without `--sync` the tool is never built or called (NFR-PERF-06).
- No tracked file is ever written (BR-F6-02).
- Build no runnable. Pass no logger when creating classes.
- Follow AGENT.md: banners, sync methods before async, Google docstrings, ERROR just before any raise, WARNING on each degraded path, lazy logs.

The pages are:
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md
- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md
- REQ-T04-06: docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md
- REQ-T09-03: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md
- The performance budget: docs/specs/05-non-functional/performance.md
- The Git host interface: docs/technical/interfaces/git-host.md
- The project-management tool interface: docs/technical/interfaces/pm-tool.md

Change no test (TKT-19).

Interface (the tests and the code meet on it): Models, in hscaffold.model.module.board.view:
- .enums: BoardDataSource CACHE="cache", FILES="files", LIVE="live"; PullRequestCell FOUND="found", NONE="none", PLAIN_GIT="plain-git", UNKNOWN="unknown".
- .screen.screen.BoardScreen: project: str, tool: Optional[str]=None, source: BoardDataSource=FILES, data_age_s: Optional[int]=None, tool_unread: bool=False, phases: List[BoardPhaseBlock]=[], warnings: List[str]=[], advice: List[str]=[] (at most 3).
- .phase.phase.BoardPhaseBlock, .ticket.ticket.BoardTicketLine and .link.link.BoardLink: as named in the classes below.

Collaborators it uses, each in its own module:
- hscaffold.module.board.view.state.state.TicketStateReader(root, config): async states(records, cache) -> Dict[str, TicketState].
- hscaffold.module.board.view.link.link.TicketLinkReader(root, host: Optional[GitHostAdapter], plain_git: bool): async links(tickets) -> Tuple[Dict[str, BoardLink], List[str]]. Its warning is "The Git host {adapter} could not be read: the pull request cells are unknown."
- hscaffold.module.board.view.sync.sync.BoardSync(adapter, cache_file): sync(cache) -> Optional[BoardCache], None when the tool cannot be read.
- hscaffold.module.board.view.advice.advice.BoardAdvice(root, config, rule): async lines(phases, rows) -> List[str].
- hscaffold.module.board.view.screen.screen.BoardScreenBuilder(): phases(records, states, links, claims, phase) -> List[BoardPhaseBlock].
- hscaffold.core.terminal.output.view.board.board.BoardScreenView(console): display(screen). Its lines: NO_TOOL_LINE "No project-management tool is configured. Columns are computed from the files.", EMPTY_LINE "The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create.", TOOL_UNREAD_LINE "{tool} could not be read. Showing the cache, {age} old.", age "2 days" for 172800 s, PLAIN_GIT_CELL "PR none (plain Git), branch {branch}" and UNKNOWN_CELL "PR unknown".
- Existing: hscaffold.module.board.flow.BoardFlow(root, console) with harness() -> HarnessConfig, which raises SEBoardConfigRefused or SEBoardModuleOff; hscaffold.module.board.board.outline.outline.BoardOutline(root) with records() -> List[BoardRecord], which raises SEBoardCreationRoadmapMissing or SEBoardCreationRoadmapMalformed (hscaffold.module.board.board.exception), and with .roadmap.rows() -> List[RoadmapTicketRow]; hscaffold.module.board.move.cache.cache.BoardCacheFile(root); hscaffold.module.board.claim.file.file.ClaimFile(root).read() -> ClaimRegister; hscaffold.module.board.column.column.BoardColumn().mapping(config); hscaffold.extension.adapter.lookup.lookup.AdapterLookup with project_tool(config, mapping) and git_host(config), which raise SERegistryError; hscaffold.core.exception.enums.ExitCode SUCCESS=0, FAILURE=1, USAGE=2; hscaffold.model.core.config.pm.enums.ProjectManagementTool.NONE; hscaffold.model.core.config.git.enums.GitHost.PLAIN.

Module hscaffold.module.board.view.view: class BoardView(BoardFlow).

ClassVars:
- SYNC_LINE: ClassVar[str] = "Syncing the board with {tool}..."
- ERROR_LINE: ClassVar[str] = "The board cannot be read: no cache, no tool and no roadmap."
- PHASE_LINE: ClassVar[str] = "No phase {phase} in the roadmap."

def __init__(self, root: Path, plain: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, host: Optional[GitHostAdapter] = None, cache_file: Optional[BoardCacheFile] = None, outline: Optional[BoardOutline] = None, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None
- console defaults to TerminalConsole(ModeProbe(plain=plain)).
- adapter and host default to None: built from harness.yaml only when needed.
- cache_file defaults to BoardCacheFile(root), outline to BoardOutline(root), and rule to None (BoardAdvice's default).

def entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None
- When subcommand is not None, it logs at DEBUG and returns without calling leave.
- Otherwise it calls leave(int(asyncio.run(self.show(sync, phase, as_json)))).

async def show(self, sync: bool = False, phase: Optional[str] = None, as_json: bool = False) -> ExitCode
1. config = self.harness(). Its exceptions propagate, as in the other board commands.
2. records = self.outline.records().
   - SEBoardCreationRoadmapMissing: display BoardScreen(project=config.project.name, tool=...) with no phases, which prints the empty line, and return SUCCESS.
   - SEBoardCreationRoadmapMalformed: console.line(LineKind.FAILED, ERROR_LINE), then console.line(LineKind.INFORMATION, error.cause), and return FAILURE.
3. Tool:
   - When config.project_management.tool is ProjectManagementTool.NONE: tool=None, cache=BoardCache(), source FILES, and the cache file is never read.
   - Otherwise: tool = config.project_management.tool.value, cache = cache_file.read(), source CACHE when it has entries, else FILES. data_age_s = the whole seconds between now (UTC) and the cache file's mtime, None when the file is missing.
   - With sync: console.line(LineKind.RUNNING, SYNC_LINE.format(tool=tool)); adapter = self.adapter or AdapterLookup().project_tool(config, BoardColumn().mapping(config)). An SERegistryError gives tool_unread=True and its cause as a warning. fresh = BoardSync(adapter, cache_file).sync(cache): None gives tool_unread=True and the cache kept; otherwise cache=fresh, source LIVE and data_age_s None.
   - Without sync, the tool is never built or called.
4. states = await TicketStateReader(root, config).states(records, cache).
5. Host: plain_git = config.git.host is GitHost.PLAIN. host = self.host, or None when plain_git, or AdapterLookup().git_host(config). An SERegistryError gives a warning and host None. Then links, warnings = await TicketLinkReader(root, host, plain_git).links(the ticket ids).
6. claims = ClaimFile(root).read(). An error of hscaffold.module.board.claim.exception gives ClaimRegister(), logged at WARNING.
7. phases = BoardScreenBuilder().phases(records, states, links, claims, phase). When phase is given and phases is empty: console.line(LineKind.REFUSED, PHASE_LINE.format(phase=phase)), return USAGE.
8. advice = await BoardAdvice(root, config, self.rule).lines(phases, {row.id: row for row in self.outline.roadmap.rows()}).
9. screen = BoardScreen(project=config.project.name, tool=tool, source=source, data_age_s=data_age_s, tool_unread=tool_unread, phases=phases, warnings=warnings, advice=advice).
10. With as_json: console.write(json.dumps(screen.model_dump(mode="json", by_alias=True), indent=2, sort_keys=True)). Otherwise BoardScreenView(self.console).display(screen). Return SUCCESS.

No tracked file is ever written. The only write is the cache of step 3, in the Git folder.

### <a id="k18"></a>K18: The hscaffold board command and its options

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K09](#k09), [K17](#k17) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/board/show/__init__.py`
- `src/hscaffold/command/board/show/show.py`
- `src/hscaffold/command/board/board.py`

**Done when:** `uv run pytest tests/command -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/command/board` and `uv run mypy src/hscaffold` print no error. `uv run hscaffold board --help` lists `--sync`, `--plain`, `--phase` and `--json`.

**Brief:**

Write `ShowCommand` in `src/hscaffold/command/board/show/show.py`, and wire it into `BoardCommand`, exactly as `interface` pins it and as K09's tests in `tests/command/board/show/` check it. `hscaffold board` with no subcommand then shows the board, with `--sync`, `--plain`, `--phase <id>` and `--json`, while `branches`, `prune`, `create` and `publish` keep working.

The file goes in a `show/` sub-folder because `src/hscaffold/command/board/` already holds five Python files (AGENT.md, File shape).

Rules:
- A command class holds no logic: no `if`, loop, `try`, `with` or comprehension (`command-logic`). It calls `BoardView.entry`, which decides whether to run.
- Typer is used only in `command/`.
- Follow AGENT.md: banners, Google docstrings, the logger stored by the class.
- Do not edit `src/hscaffold/command/README.md`, which T5.18 holds.

The pages are:
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- REQ-T09-03: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md
- The repository layout: docs/specs/03-technical/repository-layout.md

Change no test (TKT-19).

Interface (the tests and the code meet on it): Existing names it is built on:
- hscaffold.command.lifecycle.lifecycle.LifecycleCommand: NAME, HELP; _roots() -> ScopeRoots(project, home); callback() -> Callable[..., None]; register(app: typer.Typer) -> None.
- hscaffold.command.board.board.BoardCommand: NAME = "board"; HELP; register(app).

Collaborator it calls: hscaffold.module.board.view.view.BoardView(root: Path, plain: bool = False, ...) with def entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None. entry shows the board and calls leave(code) only when subcommand is None.

Module hscaffold.command.board.show.show: class ShowCommand(LifecycleCommand). It holds no logic: no branch, loop, try, with or comprehension.

ClassVars:
- NAME: ClassVar[str] = "board"
- HELP: ClassVar[str] = "Show the board: per phase, each ticket under its column, with its worktree and pull request."
- SYNC_HELP: ClassVar[str] = "Recompute the columns from the project-management tool first, and refresh the local cache."
- PLAIN_HELP: ClassVar[str] = "Print plain text, with no colour, icon or box drawing."
- PHASE_HELP: ClassVar[str] = "Show only this phase, such as P6."
- JSON_HELP: ClassVar[str] = "Print the board as JSON for a script."

Methods:
- def __init__(self, logger: Optional[Logger] = None) -> None
- def callback(self) -> Callable[..., None]: returns self.show.
- def register(self, app: typer.Typer) -> None: app.callback(invoke_without_command=True, help=self.HELP)(self.show), on the board group.
- def show(self, ctx: typer.Context, sync: Annotated[bool, typer.Option("--sync", help=ShowCommand.SYNC_HELP)] = False, plain: Annotated[bool, typer.Option("--plain", help=ShowCommand.PLAIN_HELP)] = False, phase: Annotated[Optional[str], typer.Option("--phase", help=ShowCommand.PHASE_HELP)] = None, as_json: Annotated[bool, typer.Option("--json", help=ShowCommand.JSON_HELP)] = False) -> None. Its body is a debug log, then BoardView(self._roots().project, plain).entry(ctx.invoked_subcommand, ctx.exit, sync, phase, as_json).

hscaffold.command.board.board.BoardCommand changes:
- It gains the attribute show (ShowCommand), built in __init__.
- register builds the group with typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=False) and calls self.show.register(group) before the other commands.
- HELP becomes "Show the board, give each branch its verdict, and delete the ones that are done."
- Everything else is unchanged.

### <a id="k19"></a>K19: READMEs of the board module, its models and the terminal kit

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K10](#k10), [K11](#k11), [K17](#k17), [K18](#k18) | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`
- `src/hscaffold/model/module/board/README.md`
- `src/hscaffold/core/terminal/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/terminal` print nothing.

**Brief:**

Update three READMEs for the board view (TKT-29), in the shape the `readme` skill gives (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works and a Mermaid diagram.

- `src/hscaffold/module/board/README.md`: add the `view/` package, which is `hscaffold board`, and how its flow works:
  - the cache and the files;
  - `--sync` the only write, in the Git folder (BR-F6-02);
  - the states from the files with no tool (BR-F6-06);
  - the links through the Git host adapter, unknown when it is down and none on plain Git;
  - the three advice lines with the start rule (BR-F5-08);
  - `--phase` and `--json`;
  - the Empty, Error, Loading and Partial states.
  Add or extend a Mermaid diagram of that flow.
- `src/hscaffold/model/module/board/README.md`: add the `view/` models (`BoardLink`, `BoardTicketLine`, `BoardPhaseBlock`, `BoardScreen`, `BoardDataSource`, `PullRequestCell`) and the kebab-case JSON of `--json`.
- `src/hscaffold/core/terminal/README.md`: add `output/view/board/`, the board screen view: the column icons, names and words, the plain form with one ticket per line, and narrow terminals under 80 columns.

Write in plain British English, with no em dash. Do not touch `src/hscaffold/command/README.md`, which T5.18 holds and which is a container's README, nor any `.graphify/` folder or `backend/models/importers.yaml`. No graph is drawn (TKT-29).

The pages are:
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md
- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md
- REQ-T09-07: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md
- The repository layout: docs/specs/03-technical/repository-layout.md

### <a id="k20"></a>K20: Tests of the board's state and link result models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/model/module/board/view/state/test_state.py`
- `tests/model/module/board/view/state/entry/test_entry.py`
- `tests/model/module/board/view/link/reading/test_reading.py`
- `tests/model/module/board/view/link/reading/entry/test_entry.py`

**Done when:** `uv run pytest tests/model/module/board/view/state tests/model/module/board/view/link/reading -n 2` collects the tests and fails only because the models do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

The person's rule (AGENT.md, enforced project-wide by T7.05): a publicly exposed method never returns a raw dictionary (`Dict[...]`, `Mapping[...]`, nor a tuple holding one); it returns a Pydantic model. `TicketStateReader.states` returns `Dict[str, TicketState]` and `TicketLinkReader.links` returns `Tuple[Dict[str, BoardLink], List[str]]`: both become the models below.

Write the tests of the four models pinned in `interface` (1 to 4), before they exist.

Follow AGENT.md, Tests:
- Each model gets one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Parametrize `test_rejects_bad_values` over every field and its own exception.
- Add tests of the duplicate-ticket validators, of `BoardStates.state_of` and `ticket_ids` (order kept, None for an unknown ticket), and of `LinkReading.link_of` (BoardLink() for an unknown ticket).
- Test that `model_dump(mode="json", by_alias=True)` gives kebab-case keys.
- Assert the specific exceptions, imported from their `exception` packages. No `__init__.py` in `tests/`, no mocks, and tests named as sentences.

The pages are:
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md
- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md
- The repository layout: docs/specs/03-technical/repository-layout.md

Interface (the tests and the code meet on it): Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).

Every model has model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode="before") named validate_&lt;field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.
- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).
- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.
- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.

2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.
- entries: List[StateEntry] = []; None becomes [].
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.
- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.
- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.
- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.

3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.
- roadmap_id: str, required, validated as StateEntry.roadmap_id is.
- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.
- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.

4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.
- entries: List[LinkEntry] = []; None becomes [].
- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.
- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.
- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.

5. The readers and the builder use them (hscaffold.module.board.view):
- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.
- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.
- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).
- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.
- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.

### <a id="k22"></a>K22: The board's state and link result models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K10](#k10), [K20](#k20) | [K23](#k23), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/view/state/__init__.py`
- `src/hscaffold/model/module/board/view/state/state.py`
- `src/hscaffold/model/module/board/view/state/exception/__init__.py`
- `src/hscaffold/model/module/board/view/state/exception/board_states_exceptions.py`
- `src/hscaffold/model/module/board/view/state/entry/__init__.py`
- `src/hscaffold/model/module/board/view/state/entry/entry.py`
- `src/hscaffold/model/module/board/view/state/entry/exception/__init__.py`
- `src/hscaffold/model/module/board/view/state/entry/exception/state_entry_exceptions.py`
- `src/hscaffold/model/module/board/view/link/reading/__init__.py`
- `src/hscaffold/model/module/board/view/link/reading/reading.py`
- `src/hscaffold/model/module/board/view/link/reading/exception/__init__.py`
- `src/hscaffold/model/module/board/view/link/reading/exception/link_reading_exceptions.py`
- `src/hscaffold/model/module/board/view/link/reading/entry/__init__.py`
- `src/hscaffold/model/module/board/view/link/reading/entry/entry.py`
- `src/hscaffold/model/module/board/view/link/reading/entry/exception/__init__.py`
- `src/hscaffold/model/module/board/view/link/reading/entry/exception/link_entry_exceptions.py`

**Done when:** `uv run pytest tests/model/module/board/view -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/model/module/board/view` and `uv run mypy src/hscaffold` print no error.

**Brief:**

The person's rule (AGENT.md, enforced project-wide by T7.05): a publicly exposed method never returns a raw dictionary (`Dict[...]`, `Mapping[...]`, nor a tuple holding one); it returns a Pydantic model. `TicketStateReader.states` returns `Dict[str, TicketState]` and `TicketLinkReader.links` returns `Tuple[Dict[str, BoardLink], List[str]]`: both become the models below.

Write the four models of `interface` (1 to 4), exactly as pinned and as K20's tests check them, one class and one file per entity, laid out as `hscaffold.model.module.board.cache` is.

Follow AGENT.md, Pydantic models and Exceptions: Google docstrings with every attribute under `Attributes:`, models never log, no `@classmethod`, no `Any` or `object`, no `|` union.

Change no test (TKT-19).

The pages are:
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md
- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md
- The repository layout: docs/specs/03-technical/repository-layout.md

Interface (the tests and the code meet on it): Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).

Every model has model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode="before") named validate_&lt;field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.
- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).
- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.
- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.

2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.
- entries: List[StateEntry] = []; None becomes [].
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.
- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.
- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.
- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.

3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.
- roadmap_id: str, required, validated as StateEntry.roadmap_id is.
- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.
- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.

4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.
- entries: List[LinkEntry] = []; None becomes [].
- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.
- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.
- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.

5. The readers and the builder use them (hscaffold.module.board.view):
- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.
- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.
- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).
- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.
- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.

### <a id="k23"></a>K23: The readers and the builder return and take the result models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K03](#k03), [K04](#k04), [K07](#k07), [K12](#k12), [K13](#k13), [K16](#k16), [K17](#k17), [K22](#k22) | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/view/state/state.py`
- `src/hscaffold/module/board/view/link/link.py`
- `src/hscaffold/module/board/view/screen/screen.py`
- `src/hscaffold/module/board/view/view.py`

**Done when:** `uv run pytest tests/module/board tests/model/module/board tests/command/board -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view` and `uv run mypy src/hscaffold` print no error.

**Brief:**

The person's rule (AGENT.md, enforced project-wide by T7.05): a publicly exposed method never returns a raw dictionary (`Dict[...]`, `Mapping[...]`, nor a tuple holding one); it returns a Pydantic model. `TicketStateReader.states` returns `Dict[str, TicketState]` and `TicketLinkReader.links` returns `Tuple[Dict[str, BoardLink], List[str]]`: both become the models below.

Change the code as `interface` (5) says and as the no-dictionary tests of K03, K04 and K07 check it: `TicketStateReader.states` returns a `BoardStates`, `TicketLinkReader.links` a `LinkReading`, `BoardScreenBuilder.phases` and its `_line` take them, and the view reads the ticket ids and the warnings from them. Keep every behaviour: the same states, links, warnings, logs and screen.

Private helpers may keep a local dictionary; no public method returns one. Follow AGENT.md: banners, sync before async, Google docstrings with `Returns:` updated, the logger stored by the class, lazy logs.

Change no test (TKT-19).

The pages are:
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md
- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md
- The repository layout: docs/specs/03-technical/repository-layout.md

Interface (the tests and the code meet on it): Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).

Every model has model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode="before") named validate_&lt;field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.
- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).
- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.
- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.

2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.
- entries: List[StateEntry] = []; None becomes [].
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.
- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.
- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.
- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.

3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.
- roadmap_id: str, required, validated as StateEntry.roadmap_id is.
- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.
- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.

4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.
- entries: List[LinkEntry] = []; None becomes [].
- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.
- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.
- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.

5. The readers and the builder use them (hscaffold.module.board.view):
- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.
- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.
- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).
- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.
- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.

### <a id="k24"></a>K24: READMEs name the board's result models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K19](#k19), [K22](#k22), [K23](#k23) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`
- `src/hscaffold/model/module/board/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` print nothing.

**Brief:**

Update two READMEs for the result models of `interface` (TKT-29), in the shape the `readme` skill gives, keeping what K19 wrote:
- `src/hscaffold/model/module/board/README.md`: add `BoardStates` with `StateEntry`, and `LinkReading` with `LinkEntry`, to the `view/` models, and say that no public method returns a raw dictionary.
- `src/hscaffold/module/board/README.md`: say that `TicketStateReader` gives a `BoardStates` and `TicketLinkReader` a `LinkReading`, which the screen builder reads; update the Mermaid diagram if it names the dictionaries.

Write in plain British English, with no em dash. Do not touch any `.graphify/` folder. No graph is drawn (TKT-29).

The pages are:
- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md
- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md
- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md
- The repository layout: docs/specs/03-technical/repository-layout.md

Interface (the tests and the code meet on it): Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).

Every model has model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode="before") named validate_&lt;field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.

1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.
- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).
- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.
- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.

2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.
- entries: List[StateEntry] = []; None becomes [].
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.
- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.
- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.
- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.

3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.
- roadmap_id: str, required, validated as StateEntry.roadmap_id is.
- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.
- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.

4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.
- entries: List[LinkEntry] = []; None becomes [].
- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.
- A @model_validator(mode="after") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.
- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.
- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.

5. The readers and the builder use them (hscaffold.module.board.view):
- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.
- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.
- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).
- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.
- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the board view models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/board/view/test_enums.py",
      "tests/model/module/board/view/link/test_link.py",
      "tests/model/module/board/view/ticket/test_ticket.py",
      "tests/model/module/board/view/phase/test_phase.py",
      "tests/model/module/board/view/screen/test_screen.py"
    ],
    "brief": "Write the tests of the Pydantic models the board screen is made of, before they exist. They are pinned in `interface`. The specification pages are:\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md\n- The repository layout: docs/specs/03-technical/repository-layout.md\n\nFollow AGENT.md, Tests:\n- Each model gets one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Parametrize `test_rejects_bad_values` over every field and its own exception.\n- Add tests of the cross-field validators: the cell and pull request mismatch, a duplicate ticket and a duplicate phase. Add tests of `BoardPhaseBlock.in_state`, `columns` (COLUMN_ORDER, empty columns left out), `done_count` and `ticket_count`, and of `BoardScreen.count`.\n- Test that more than ADVICE_MAX advice lines are refused, and that `model_dump(mode=\"json\", by_alias=True)` gives kebab-case keys.\n- `tests/model/module/board/view/test_enums.py` holds one `TestEnums` class over `BoardDataSource` and `PullRequestCell`: their values, kebab-case, `@unique`.\n- Assert the specific exceptions, imported from their `exception` packages. No `__init__.py` in `tests/`, no mocks, and tests named as sentences.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.board.view. These are Pydantic v2 models, never dataclasses, and they import only hscaffold.model and hscaffold.core.exception.\n\nEvery model:\n- has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True);\n- gives every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> that raises the field's own exception;\n- turns None into the field's default, refuses a bool where an int is expected, strips strings and refuses empty ones.\n\nEvery exception subclasses its model's base exception, which subclasses SEInvalidModelException of hscaffold.core.exception.base_exceptions. It is raised with (cause: str, action: str), as SEBoardRegisterInvalidUrl(f\"Invalid url: {value!r}.\", \"Must be a non-empty string.\") is. Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.enums\n- @unique class BoardDataSource(StrEnum): CACHE = \"cache\", FILES = \"files\", LIVE = \"live\".\n- @unique class PullRequestCell(StrEnum): FOUND = \"found\", NONE = \"none\", PLAIN_GIT = \"plain-git\", UNKNOWN = \"unknown\".\n\n2. hscaffold.model.module.board.view.link.link: class BoardLink(BaseModel), the worktree and pull request of one ticket.\n- CHECKS_FAILED_MIN: ClassVar[int] = 0\n- PULL_REQUEST_MIN: ClassVar[int] = 1\n- worktree: Optional[str] = None: the worktree folder, relative to the project root, written with /.\n- branch: Optional[str] = None\n- pull_request: Optional[int] = None: the number, at least PULL_REQUEST_MIN.\n- cell: PullRequestCell = PullRequestCell.NONE: a member or its exact value.\n- checks_failed: int = 0: at least CHECKS_FAILED_MIN.\n- @model_validator(mode=\"after\") validate_cell raises SEBoardLinkCellMismatch when FOUND has no pull_request, when another cell has a pull_request, or when PLAIN_GIT has no branch.\n- hscaffold.model.module.board.view.link.exception, file board_link_exceptions.py: SEInvalidBoardLinkException first, then SEBoardLinkCellMismatch, SEBoardLinkInvalidBranch, SEBoardLinkInvalidCell, SEBoardLinkInvalidChecksFailed, SEBoardLinkInvalidPullRequest, SEBoardLinkInvalidWorktree.\n\n3. hscaffold.model.module.board.view.ticket.ticket: class BoardTicketLine(BaseModel), one ticket of the screen.\n- TICKET_ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n- REQUIRED: ClassVar[Dict[str, str]] = {\"roadmap_id\": \"roadmap-id\", \"title\": \"title\", \"state\": \"state\"}. A @model_validator(mode=\"before\") validate_required sets a missing required field to None, so that its own validator refuses it.\n- roadmap_id: str: matches TICKET_ID_PATTERN.\n- title: str\n- state: TicketState, from hscaffold.model.extension.adapter.pm.enums: a member or its exact value.\n- assignee: Optional[str] = None\n- blocked_by: List[str] = []: ticket ids, each matching TICKET_ID_PATTERN.\n- link: BoardLink = BoardLink(): a BoardLink or its mapping.\n- hscaffold.model.module.board.view.ticket.exception, file board_ticket_line_exceptions.py: SEInvalidBoardTicketLineException first, then SEBoardTicketLineInvalidAssignee, SEBoardTicketLineInvalidBlockedBy, SEBoardTicketLineInvalidLink, SEBoardTicketLineInvalidRoadmapId, SEBoardTicketLineInvalidState, SEBoardTicketLineInvalidTitle.\n\n4. hscaffold.model.module.board.view.phase.phase: class BoardPhaseBlock(BaseModel), one phase block.\n- PHASE_ID_PATTERN: ClassVar[str] = r\"^P\\d+$\"\n- REQUIRED: ClassVar[Dict[str, str]] = {\"roadmap_id\": \"roadmap-id\", \"title\": \"title\"}\n- COLUMN_ORDER: ClassVar[List[TicketState]] = [TicketState.DONE, TicketState.RUNNING, TicketState.IN_REVIEW, TicketState.PLANNED, TicketState.READY, TicketState.BACKLOG]\n- roadmap_id: str: matches PHASE_ID_PATTERN.\n- title: str\n- tickets: List[BoardTicketLine] = []: lines or their mappings.\n- @model_validator(mode=\"after\") validate_tickets raises SEBoardPhaseBlockDuplicateTicket when two lines share a roadmap_id.\n- def in_state(self, state: TicketState) -> List[BoardTicketLine]: the lines in that state, in their order.\n- def columns(self) -> List[TicketState]: COLUMN_ORDER, keeping only the states that hold a line.\n- @property def done_count(self) -> int: the lines in DONE.\n- @property def ticket_count(self) -> int: every line.\n- hscaffold.model.module.board.view.phase.exception, file board_phase_block_exceptions.py: SEInvalidBoardPhaseBlockException first, then SEBoardPhaseBlockDuplicateTicket, SEBoardPhaseBlockInvalidRoadmapId, SEBoardPhaseBlockInvalidTickets, SEBoardPhaseBlockInvalidTitle.\n\n5. hscaffold.model.module.board.view.screen.screen: class BoardScreen(BaseModel), the whole board screen. It is also the --json document.\n- ADVICE_MAX: ClassVar[int] = 3\n- DATA_AGE_S_MIN: ClassVar[int] = 0\n- REQUIRED: ClassVar[Dict[str, str]] = {\"project\": \"project\"}\n- project: str\n- tool: Optional[str] = None: the configured project-management tool value, None when no tool.\n- source: BoardDataSource = BoardDataSource.FILES\n- data_age_s: Optional[int] = None: the age of the cached columns in whole seconds, at least DATA_AGE_S_MIN.\n- tool_unread: bool = False: True when --sync could not read the tool.\n- phases: List[BoardPhaseBlock] = []\n- warnings: List[str] = []: each stripped and non-empty.\n- advice: List[str] = []: each stripped and non-empty, at most ADVICE_MAX.\n- @model_validator(mode=\"after\") validate_phases raises SEBoardScreenDuplicatePhase when two phases share a roadmap_id.\n- def count(self, state: TicketState) -> int: the lines in that state across every phase.\n- hscaffold.model.module.board.view.screen.exception, file board_screen_exceptions.py: SEInvalidBoardScreenException first, then SEBoardScreenDuplicatePhase, SEBoardScreenInvalidAdvice, SEBoardScreenInvalidDataAge, SEBoardScreenInvalidPhases, SEBoardScreenInvalidProject, SEBoardScreenInvalidSource, SEBoardScreenInvalidTool, SEBoardScreenInvalidToolUnread, SEBoardScreenInvalidWarnings.\n\nmodel_dump(mode=\"json\", by_alias=True) gives kebab-case keys: roadmap-id, blocked-by, pull-request, checks-failed, data-age-s, tool-unread.",
    "done_when": "`uv run pytest tests/model/module/board/view -n 2` collects every test and fails only because the `hscaffold.model.module.board.view` modules do not exist yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check tests/model/module/board/view` prints no error.",
    "interface": "Package hscaffold.model.module.board.view. These are Pydantic v2 models, never dataclasses, and they import only hscaffold.model and hscaffold.core.exception.\n\nEvery model:\n- has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True);\n- gives every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> that raises the field's own exception;\n- turns None into the field's default, refuses a bool where an int is expected, strips strings and refuses empty ones.\n\nEvery exception subclasses its model's base exception, which subclasses SEInvalidModelException of hscaffold.core.exception.base_exceptions. It is raised with (cause: str, action: str), as SEBoardRegisterInvalidUrl(f\"Invalid url: {value!r}.\", \"Must be a non-empty string.\") is. Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.enums\n- @unique class BoardDataSource(StrEnum): CACHE = \"cache\", FILES = \"files\", LIVE = \"live\".\n- @unique class PullRequestCell(StrEnum): FOUND = \"found\", NONE = \"none\", PLAIN_GIT = \"plain-git\", UNKNOWN = \"unknown\".\n\n2. hscaffold.model.module.board.view.link.link: class BoardLink(BaseModel), the worktree and pull request of one ticket.\n- CHECKS_FAILED_MIN: ClassVar[int] = 0\n- PULL_REQUEST_MIN: ClassVar[int] = 1\n- worktree: Optional[str] = None: the worktree folder, relative to the project root, written with /.\n- branch: Optional[str] = None\n- pull_request: Optional[int] = None: the number, at least PULL_REQUEST_MIN.\n- cell: PullRequestCell = PullRequestCell.NONE: a member or its exact value.\n- checks_failed: int = 0: at least CHECKS_FAILED_MIN.\n- @model_validator(mode=\"after\") validate_cell raises SEBoardLinkCellMismatch when FOUND has no pull_request, when another cell has a pull_request, or when PLAIN_GIT has no branch.\n- hscaffold.model.module.board.view.link.exception, file board_link_exceptions.py: SEInvalidBoardLinkException first, then SEBoardLinkCellMismatch, SEBoardLinkInvalidBranch, SEBoardLinkInvalidCell, SEBoardLinkInvalidChecksFailed, SEBoardLinkInvalidPullRequest, SEBoardLinkInvalidWorktree.\n\n3. hscaffold.model.module.board.view.ticket.ticket: class BoardTicketLine(BaseModel), one ticket of the screen.\n- TICKET_ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n- REQUIRED: ClassVar[Dict[str, str]] = {\"roadmap_id\": \"roadmap-id\", \"title\": \"title\", \"state\": \"state\"}. A @model_validator(mode=\"before\") validate_required sets a missing required field to None, so that its own validator refuses it.\n- roadmap_id: str: matches TICKET_ID_PATTERN.\n- title: str\n- state: TicketState, from hscaffold.model.extension.adapter.pm.enums: a member or its exact value.\n- assignee: Optional[str] = None\n- blocked_by: List[str] = []: ticket ids, each matching TICKET_ID_PATTERN.\n- link: BoardLink = BoardLink(): a BoardLink or its mapping.\n- hscaffold.model.module.board.view.ticket.exception, file board_ticket_line_exceptions.py: SEInvalidBoardTicketLineException first, then SEBoardTicketLineInvalidAssignee, SEBoardTicketLineInvalidBlockedBy, SEBoardTicketLineInvalidLink, SEBoardTicketLineInvalidRoadmapId, SEBoardTicketLineInvalidState, SEBoardTicketLineInvalidTitle.\n\n4. hscaffold.model.module.board.view.phase.phase: class BoardPhaseBlock(BaseModel), one phase block.\n- PHASE_ID_PATTERN: ClassVar[str] = r\"^P\\d+$\"\n- REQUIRED: ClassVar[Dict[str, str]] = {\"roadmap_id\": \"roadmap-id\", \"title\": \"title\"}\n- COLUMN_ORDER: ClassVar[List[TicketState]] = [TicketState.DONE, TicketState.RUNNING, TicketState.IN_REVIEW, TicketState.PLANNED, TicketState.READY, TicketState.BACKLOG]\n- roadmap_id: str: matches PHASE_ID_PATTERN.\n- title: str\n- tickets: List[BoardTicketLine] = []: lines or their mappings.\n- @model_validator(mode=\"after\") validate_tickets raises SEBoardPhaseBlockDuplicateTicket when two lines share a roadmap_id.\n- def in_state(self, state: TicketState) -> List[BoardTicketLine]: the lines in that state, in their order.\n- def columns(self) -> List[TicketState]: COLUMN_ORDER, keeping only the states that hold a line.\n- @property def done_count(self) -> int: the lines in DONE.\n- @property def ticket_count(self) -> int: every line.\n- hscaffold.model.module.board.view.phase.exception, file board_phase_block_exceptions.py: SEInvalidBoardPhaseBlockException first, then SEBoardPhaseBlockDuplicateTicket, SEBoardPhaseBlockInvalidRoadmapId, SEBoardPhaseBlockInvalidTickets, SEBoardPhaseBlockInvalidTitle.\n\n5. hscaffold.model.module.board.view.screen.screen: class BoardScreen(BaseModel), the whole board screen. It is also the --json document.\n- ADVICE_MAX: ClassVar[int] = 3\n- DATA_AGE_S_MIN: ClassVar[int] = 0\n- REQUIRED: ClassVar[Dict[str, str]] = {\"project\": \"project\"}\n- project: str\n- tool: Optional[str] = None: the configured project-management tool value, None when no tool.\n- source: BoardDataSource = BoardDataSource.FILES\n- data_age_s: Optional[int] = None: the age of the cached columns in whole seconds, at least DATA_AGE_S_MIN.\n- tool_unread: bool = False: True when --sync could not read the tool.\n- phases: List[BoardPhaseBlock] = []\n- warnings: List[str] = []: each stripped and non-empty.\n- advice: List[str] = []: each stripped and non-empty, at most ADVICE_MAX.\n- @model_validator(mode=\"after\") validate_phases raises SEBoardScreenDuplicatePhase when two phases share a roadmap_id.\n- def count(self, state: TicketState) -> int: the lines in that state across every phase.\n- hscaffold.model.module.board.view.screen.exception, file board_screen_exceptions.py: SEInvalidBoardScreenException first, then SEBoardScreenDuplicatePhase, SEBoardScreenInvalidAdvice, SEBoardScreenInvalidDataAge, SEBoardScreenInvalidPhases, SEBoardScreenInvalidProject, SEBoardScreenInvalidSource, SEBoardScreenInvalidTool, SEBoardScreenInvalidToolUnread, SEBoardScreenInvalidWarnings.\n\nmodel_dump(mode=\"json\", by_alias=True) gives kebab-case keys: roadmap-id, blocked-by, pull-request, checks-failed, data-age-s, tool-unread.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Snapshot tests of the board screen in the terminal kit, one per screen state",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/terminal/output/view/board/board/helpers.py",
      "tests/core/terminal/output/view/board/board/test_plain.py",
      "tests/core/terminal/output/view/board/board/test_rich.py",
      "tests/core/terminal/output/view/board/board/test_narrow.py",
      "tests/core/terminal/output/view/board/board/test_state.py"
    ],
    "brief": "Write the tests of `BoardScreenView`, the terminal-kit view that prints a `BoardScreen`. It is pinned in `interface`. It is the screen S-F6-01, so write one test per screen state that the screen page shows: Empty, Partial (tool unread and host unknown), Done, No tool and Plain Git. Loading and Error are printed by the board flow and are tested elsewhere.\n\nThe pages are:\n- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- REQ-T09-03: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md\n- REQ-T09-05: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md\n- REQ-T09-07: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md\n- D32: docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n- The accessibility budget: docs/specs/05-non-functional/accessibility.md\n- The platforms budget: docs/specs/05-non-functional/platforms.md\n\nBuild a `TerminalConsole(ModeProbe(environment=..., stdout=io.StringIO(), stdin=..., plain=...))` and read what it wrote.\n- `test_plain.py` holds exact plain snapshots (`plain=True`, no TTY): no ESC byte, no CR, only ASCII, the same bytes on every system, one ticket per line, each ticket line starting with its column word.\n- `test_rich.py` drives rich mode through stand-in TTY streams, as `tests/core/terminal/` already does. It checks the icons, that each icon goes with its name and count, and that NO_COLOR gives plain output.\n- `test_narrow.py` covers a width under 80: the details on a second line and titles cut with an ellipsis.\n- `test_state.py` holds one test per screen state.\n- `helpers.py` holds the shared screens and the snapshot texts. Module-level constants are allowed there, as in `tests/module/board/move/conftest.py`.\n\nKeep every line under 100 columns. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Models it prints. They live in hscaffold.model.module.board.view, are frozen, forbid extra keys and have kebab-case aliases:\n- .enums: BoardDataSource(StrEnum) CACHE=\"cache\", FILES=\"files\", LIVE=\"live\"; PullRequestCell(StrEnum) FOUND=\"found\", NONE=\"none\", PLAIN_GIT=\"plain-git\", UNKNOWN=\"unknown\".\n- .link.link.BoardLink: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=NONE, checks_failed: int=0. FOUND needs a pull_request, the other cells none, and PLAIN_GIT a branch.\n- .ticket.ticket.BoardTicketLine: roadmap_id: str (T<n>.<nn>), title: str, state: TicketState (hscaffold.model.extension.adapter.pm.enums), assignee: Optional[str]=None, blocked_by: List[str]=[], link: BoardLink=BoardLink().\n- .phase.phase.BoardPhaseBlock: roadmap_id: str (P<n>), title: str, tickets: List[BoardTicketLine]=[]. COLUMN_ORDER = [DONE, RUNNING, IN_REVIEW, PLANNED, READY, BACKLOG]. def in_state(self, state: TicketState) -> List[BoardTicketLine]; def columns(self) -> List[TicketState] (the non-empty states, in COLUMN_ORDER); @property done_count -> int; @property ticket_count -> int.\n- .screen.screen.BoardScreen: project: str, tool: Optional[str]=None, source: BoardDataSource=FILES, data_age_s: Optional[int]=None, tool_unread: bool=False, phases: List[BoardPhaseBlock]=[], warnings: List[str]=[], advice: List[str]=[] (at most ADVICE_MAX=3). def count(self, state: TicketState) -> int.\n\nModule hscaffold.core.terminal.output.view.board.board: class BoardScreenView(TerminalView[BoardScreen]). The base is hscaffold.core.terminal.output.view.view.TerminalView, whose __init__(console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) sets self.console and self.logger.\n\nClassVars:\n- COMMAND: ClassVar[str] = \"board\"\n- WIDE_COLS_MIN: ClassVar[int] = 80\n- TITLE_COLS_MAX: ClassVar[int] = 24\n- COLUMN_ICONS: ClassVar[Dict[TicketState, str]] = {BACKLOG: \"📥\", READY: \"🟢\", PLANNED: \"📋\", RUNNING: \"🔄\", IN_REVIEW: \"👀\", DONE: \"🏁\"}\n- COLUMN_NAMES: ClassVar[Dict[TicketState, str]] = {BACKLOG: \"Backlog\", READY: \"Ready\", PLANNED: \"Planned\", RUNNING: \"Running\", IN_REVIEW: \"In review\", DONE: \"Done\"}\n- COLUMN_WORDS: ClassVar[Dict[TicketState, str]] = {BACKLOG: \"backlog\", READY: \"ready\", PLANNED: \"planned\", RUNNING: \"running\", IN_REVIEW: \"review\", DONE: \"done\"}\n- COMPACT: ClassVar[FrozenSet[TicketState]] = frozenset({DONE, READY, BACKLOG})\n- EMPTY_LINE: ClassVar[str] = \"The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create.\"\n- NO_TOOL_LINE: ClassVar[str] = \"No project-management tool is configured. Columns are computed from the files.\"\n- TOOL_UNREAD_LINE: ClassVar[str] = \"{tool} could not be read. Showing the cache, {age} old.\"\n- TOOL_UNREAD_BARE_LINE: ClassVar[str] = \"{tool} could not be read. Showing the cache.\"\n- PLAIN_GIT_CELL: ClassVar[str] = \"PR none (plain Git), branch {branch}\"\n- UNKNOWN_CELL: ClassVar[str] = \"PR unknown\"\n\nMethods:\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- def age_text(self, age_s: int) -> str: under 60 gives f\"{age_s} s\"; under 3600 gives f\"{age_s // 60} min\"; under 86400 gives f\"{age_s // 3600} h\"; otherwise days = age_s // 86400 gives \"1 day\" when days == 1, else f\"{days} days\".\n- def display(self, shown: BoardScreen) -> None: prints the whole screen through self.console and never through print. It raises nothing.\n\nWhat display prints, in order. plain = console.probe.is_plain(); width = console.probe.width(); narrow = width is not None and width < WIDE_COLS_MIN.\n\n1. The header, through console.header(COMMAND, title). Plain gives \"board: <title>\" then a rule of \"-\". Rich gives \"🗂️ board: <title>\" then a rule.\n   - title = f\"{project} roadmap on {tool or 'no tool'}, {freshness}, {count(RUNNING)} running, {count(IN_REVIEW)} in review\".\n   - freshness is \"live\" for LIVE, f\"synced {age_text(data_age_s)} ago\" for CACHE with an age, \"cached\" for CACHE without one, and \"from the files\" for FILES.\n2. When tool is None: console.line(LineKind.INFORMATION, NO_TOOL_LINE).\n3. When tool_unread: console.line(LineKind.WARNING, TOOL_UNREAD_LINE.format(tool=tool, age=age_text(data_age_s))), or TOOL_UNREAD_BARE_LINE.format(tool=tool) when data_age_s is None.\n4. Each warning: console.line(LineKind.WARNING, warning).\n5. When phases is empty: console.line(LineKind.INFORMATION, EMPTY_LINE). Otherwise, for each phase, one empty line, then the phase line f\"{roadmap_id} {title} [done {done_count}/{ticket_count}]\". Then, for each state of phase.columns():\n   - Plain: the column line f\"  {COLUMN_WORDS[s]} ({n})\", then one line per ticket, f\"    {COLUMN_WORDS[s]} {id} {title}{details}\".\n   - Rich, state in COMPACT: one line f\"  {COLUMN_ICONS[s]} {COLUMN_NAMES[s]} ({n})  \" + \"  \".join(items). An item is the ticket id, plus f\" waits for {' '.join(blocked_by)}\" when a BACKLOG ticket has blocked_by.\n   - Rich, other states: the line f\"  {COLUMN_ICONS[s]} {COLUMN_NAMES[s]} ({n})\", then one line per ticket, f\"    {id} {title}{details}\".\n6. Each advice line: one empty line before the first, then console.line(LineKind.NEXT_STEP, line) for each. That gives \"💡 next step ...\", or \"[next] next step ...\" in plain.\n\nThe details of a ticket line:\n- details = \"\" when there are no parts, else \", \" + \", \".join(parts).\n- The parts, in order: the assignee when set; the link parts; f\"waits for {' '.join(blocked_by)}\" for a BACKLOG ticket with blocked_by.\n- The link parts: FOUND gives [f\"PR #{pull_request}\"], plus f\"checks: {checks_failed} failed\" when checks_failed > 0. PLAIN_GIT gives [PLAIN_GIT_CELL.format(branch=branch)]. UNKNOWN gives [UNKNOWN_CELL], plus f\"worktree {worktree}\" when set. NONE gives [f\"worktree {worktree}\"] when set, else [].\n\nNarrow terminals:\n- A title wider than TITLE_COLS_MAX columns (console.cell_width) is cut to TITLE_COLS_MAX - 1 columns plus \"…\" in rich, and to TITLE_COLS_MAX - 3 plus \"...\" in plain.\n- The details move to a second line, f\"      {', '.join(parts)}\" (six spaces).\n- A plain pipe has width None, so it is never narrow.\n\nIndentation is kept. Plain lines go through console.write. Rich lines go through console.renderer().print(rich.text.Text(...), soft_wrap=True): the phase line in ThemeRole.ACCENT and each column lead styled by its state. No line is wider than 100 columns.",
    "done_when": "`uv run pytest tests/core/terminal/output/view/board -n 2` collects every test and fails only because `hscaffold.core.terminal.output.view.board.board` and the board view models do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Models it prints. They live in hscaffold.model.module.board.view, are frozen, forbid extra keys and have kebab-case aliases:\n- .enums: BoardDataSource(StrEnum) CACHE=\"cache\", FILES=\"files\", LIVE=\"live\"; PullRequestCell(StrEnum) FOUND=\"found\", NONE=\"none\", PLAIN_GIT=\"plain-git\", UNKNOWN=\"unknown\".\n- .link.link.BoardLink: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=NONE, checks_failed: int=0. FOUND needs a pull_request, the other cells none, and PLAIN_GIT a branch.\n- .ticket.ticket.BoardTicketLine: roadmap_id: str (T<n>.<nn>), title: str, state: TicketState (hscaffold.model.extension.adapter.pm.enums), assignee: Optional[str]=None, blocked_by: List[str]=[], link: BoardLink=BoardLink().\n- .phase.phase.BoardPhaseBlock: roadmap_id: str (P<n>), title: str, tickets: List[BoardTicketLine]=[]. COLUMN_ORDER = [DONE, RUNNING, IN_REVIEW, PLANNED, READY, BACKLOG]. def in_state(self, state: TicketState) -> List[BoardTicketLine]; def columns(self) -> List[TicketState] (the non-empty states, in COLUMN_ORDER); @property done_count -> int; @property ticket_count -> int.\n- .screen.screen.BoardScreen: project: str, tool: Optional[str]=None, source: BoardDataSource=FILES, data_age_s: Optional[int]=None, tool_unread: bool=False, phases: List[BoardPhaseBlock]=[], warnings: List[str]=[], advice: List[str]=[] (at most ADVICE_MAX=3). def count(self, state: TicketState) -> int.\n\nModule hscaffold.core.terminal.output.view.board.board: class BoardScreenView(TerminalView[BoardScreen]). The base is hscaffold.core.terminal.output.view.view.TerminalView, whose __init__(console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) sets self.console and self.logger.\n\nClassVars:\n- COMMAND: ClassVar[str] = \"board\"\n- WIDE_COLS_MIN: ClassVar[int] = 80\n- TITLE_COLS_MAX: ClassVar[int] = 24\n- COLUMN_ICONS: ClassVar[Dict[TicketState, str]] = {BACKLOG: \"📥\", READY: \"🟢\", PLANNED: \"📋\", RUNNING: \"🔄\", IN_REVIEW: \"👀\", DONE: \"🏁\"}\n- COLUMN_NAMES: ClassVar[Dict[TicketState, str]] = {BACKLOG: \"Backlog\", READY: \"Ready\", PLANNED: \"Planned\", RUNNING: \"Running\", IN_REVIEW: \"In review\", DONE: \"Done\"}\n- COLUMN_WORDS: ClassVar[Dict[TicketState, str]] = {BACKLOG: \"backlog\", READY: \"ready\", PLANNED: \"planned\", RUNNING: \"running\", IN_REVIEW: \"review\", DONE: \"done\"}\n- COMPACT: ClassVar[FrozenSet[TicketState]] = frozenset({DONE, READY, BACKLOG})\n- EMPTY_LINE: ClassVar[str] = \"The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create.\"\n- NO_TOOL_LINE: ClassVar[str] = \"No project-management tool is configured. Columns are computed from the files.\"\n- TOOL_UNREAD_LINE: ClassVar[str] = \"{tool} could not be read. Showing the cache, {age} old.\"\n- TOOL_UNREAD_BARE_LINE: ClassVar[str] = \"{tool} could not be read. Showing the cache.\"\n- PLAIN_GIT_CELL: ClassVar[str] = \"PR none (plain Git), branch {branch}\"\n- UNKNOWN_CELL: ClassVar[str] = \"PR unknown\"\n\nMethods:\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- def age_text(self, age_s: int) -> str: under 60 gives f\"{age_s} s\"; under 3600 gives f\"{age_s // 60} min\"; under 86400 gives f\"{age_s // 3600} h\"; otherwise days = age_s // 86400 gives \"1 day\" when days == 1, else f\"{days} days\".\n- def display(self, shown: BoardScreen) -> None: prints the whole screen through self.console and never through print. It raises nothing.\n\nWhat display prints, in order. plain = console.probe.is_plain(); width = console.probe.width(); narrow = width is not None and width < WIDE_COLS_MIN.\n\n1. The header, through console.header(COMMAND, title). Plain gives \"board: <title>\" then a rule of \"-\". Rich gives \"🗂️ board: <title>\" then a rule.\n   - title = f\"{project} roadmap on {tool or 'no tool'}, {freshness}, {count(RUNNING)} running, {count(IN_REVIEW)} in review\".\n   - freshness is \"live\" for LIVE, f\"synced {age_text(data_age_s)} ago\" for CACHE with an age, \"cached\" for CACHE without one, and \"from the files\" for FILES.\n2. When tool is None: console.line(LineKind.INFORMATION, NO_TOOL_LINE).\n3. When tool_unread: console.line(LineKind.WARNING, TOOL_UNREAD_LINE.format(tool=tool, age=age_text(data_age_s))), or TOOL_UNREAD_BARE_LINE.format(tool=tool) when data_age_s is None.\n4. Each warning: console.line(LineKind.WARNING, warning).\n5. When phases is empty: console.line(LineKind.INFORMATION, EMPTY_LINE). Otherwise, for each phase, one empty line, then the phase line f\"{roadmap_id} {title} [done {done_count}/{ticket_count}]\". Then, for each state of phase.columns():\n   - Plain: the column line f\"  {COLUMN_WORDS[s]} ({n})\", then one line per ticket, f\"    {COLUMN_WORDS[s]} {id} {title}{details}\".\n   - Rich, state in COMPACT: one line f\"  {COLUMN_ICONS[s]} {COLUMN_NAMES[s]} ({n})  \" + \"  \".join(items). An item is the ticket id, plus f\" waits for {' '.join(blocked_by)}\" when a BACKLOG ticket has blocked_by.\n   - Rich, other states: the line f\"  {COLUMN_ICONS[s]} {COLUMN_NAMES[s]} ({n})\", then one line per ticket, f\"    {id} {title}{details}\".\n6. Each advice line: one empty line before the first, then console.line(LineKind.NEXT_STEP, line) for each. That gives \"💡 next step ...\", or \"[next] next step ...\" in plain.\n\nThe details of a ticket line:\n- details = \"\" when there are no parts, else \", \" + \", \".join(parts).\n- The parts, in order: the assignee when set; the link parts; f\"waits for {' '.join(blocked_by)}\" for a BACKLOG ticket with blocked_by.\n- The link parts: FOUND gives [f\"PR #{pull_request}\"], plus f\"checks: {checks_failed} failed\" when checks_failed > 0. PLAIN_GIT gives [PLAIN_GIT_CELL.format(branch=branch)]. UNKNOWN gives [UNKNOWN_CELL], plus f\"worktree {worktree}\" when set. NONE gives [f\"worktree {worktree}\"] when set, else [].\n\nNarrow terminals:\n- A title wider than TITLE_COLS_MAX columns (console.cell_width) is cut to TITLE_COLS_MAX - 1 columns plus \"…\" in rich, and to TITLE_COLS_MAX - 3 plus \"...\" in plain.\n- The details move to a second line, f\"      {', '.join(parts)}\" (six spaces).\n- A plain pipe has width None, so it is never narrow.\n\nIndentation is kept. Plain lines go through console.write. Rich lines go through console.renderer().print(rich.text.Text(...), soft_wrap=True): the phase line in ThemeRole.ACCENT and each column lead styled by its state. No line is wider than 100 columns.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the ticket states computed from the files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/view/state/test_state.py"
    ],
    "brief": "Write the tests of `TicketStateReader`, which gives each ticket of the roadmap its column. A ticket takes the cached column when the board cache has one, and otherwise a column computed from the files and the repository. The interface is pinned in `interface`. The pages are:\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md (\"With no tool, there is no column: the states are shown from the files.\")\n- REQ-T04-06: docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md\n- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md\n\nUse a real Git repository in tmp_path, as `tests/module/ticket/start/` and `tests/module/board/move/conftest.py` do. Give a stand-in `DoneTickets` and `TicketRunRecord` through the constructor where a real journal is impractical. A stand-in subclass in its own file is not needed if the real ones work on the tmp repository.\n\nCover these cases:\n- each of the six states from the files;\n- a cached column winning over the files;\n- an epic or phase record left out;\n- a ticket whose prerequisite is not done staying in backlog;\n- the files left unchanged afterwards: `git status --porcelain` is the same before and after.\n\nAsync code runs through `asyncio.run`, never an async test. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.view.state.state: class TicketStateReader.\n\nIt is built on these existing names:\n- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind: BoardItemKind, title, parent, blocked_by: List[str], milestone.\n- hscaffold.model.extension.adapter.pm.enums: BoardItemKind.TICKET; TicketState BACKLOG, READY, PLANNED, RUNNING, IN_REVIEW, DONE.\n- hscaffold.model.module.board.cache.cache.BoardCache: def state_of(self, roadmap_id: str) -> Optional[TicketState].\n- hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch): def finished(self) -> Set[str]; async def merged(self) -> Set[str].\n- hscaffold.module.ticket.start.rule.record.record.TicketRunRecord(root): async def started(self, ticket_id: str) -> bool; async def complete(self, ticket_id: str) -> bool.\n- hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder): def exists(self) -> bool.\n- hscaffold.model.core.config.harness.config.config.HarnessConfig: config.git.development_branch.\n\nTICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n\ndef __init__(self, root: Path, config: HarnessConfig, done: Optional[DoneTickets] = None, record: Optional[TicketRunRecord] = None, logger: Optional[Logger] = None) -> None\n- done defaults to DoneTickets(root, config.git.development_branch).\n- record defaults to TicketRunRecord(root).\n\nasync def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> Dict[str, TicketState]\n- Returns one entry per record of kind BoardItemKind.TICKET, keyed by roadmap_id. Phase and epic records are left out.\n- For each ticket: when cache.state_of(id) is not None, that state. Otherwise the first rule that holds:\n  1. id in await done.merged() gives DONE.\n  2. id in done.finished(), or await record.complete(id), gives IN_REVIEW.\n  3. await record.started(id) gives RUNNING.\n  4. TicketPlanFile(root / TICKETS_FOLDER / id).exists() gives PLANNED.\n  5. Every id of blocked_by in merged | finished gives READY.\n  6. Otherwise BACKLOG.\n- merged and finished are read once per call.\n- Nothing is written, and nothing is raised for a ticket with no folder.\n- The caller passes an empty BoardCache() when no project-management tool is configured.\n\nThe no-dictionary change, asked by the person: a publicly exposed method never returns a raw dictionary (`Dict[...]`, `Mapping[...]`, nor a tuple holding one); it returns a Pydantic model. `states` now returns a `BoardStates`, one `StateEntry` per ticket record in the order of the records. Change the tests of `tests/module/board/view/state/test_state.py` to read a ticket's state with `state_of` and the order with `ticket_ids`, keeping every case they check now. Where this differs from the interface above, the no-dictionary change wins. Change no other file (TKT-19).\n\nThe models and signatures of the no-dictionary change:\nPackage hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).\n\nEvery model has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.\n- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).\n- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.\n- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.\n\n2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.\n- entries: List[StateEntry] = []; None becomes [].\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.\n- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.\n- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.\n- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.\n\n3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.\n- roadmap_id: str, required, validated as StateEntry.roadmap_id is.\n- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.\n- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.\n\n4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.\n- entries: List[LinkEntry] = []; None becomes [].\n- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.\n- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.\n- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.\n\n5. The readers and the builder use them (hscaffold.module.board.view):\n- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.\n- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.\n- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).\n- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.\n- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.",
    "done_when": "`uv run pytest tests/module/board/view/state -n 2` collects the tests and fails only because `hscaffold.module.board.view.state.state` does not exist yet. `uv run pytest tests/convention -n 2` passes. After the no-dictionary change, the tests fail only because the models it names do not exist yet or the readers still return dictionaries.",
    "interface": "Module hscaffold.module.board.view.state.state: class TicketStateReader.\n\nIt is built on these existing names:\n- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind: BoardItemKind, title, parent, blocked_by: List[str], milestone.\n- hscaffold.model.extension.adapter.pm.enums: BoardItemKind.TICKET; TicketState BACKLOG, READY, PLANNED, RUNNING, IN_REVIEW, DONE.\n- hscaffold.model.module.board.cache.cache.BoardCache: def state_of(self, roadmap_id: str) -> Optional[TicketState].\n- hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch): def finished(self) -> Set[str]; async def merged(self) -> Set[str].\n- hscaffold.module.ticket.start.rule.record.record.TicketRunRecord(root): async def started(self, ticket_id: str) -> bool; async def complete(self, ticket_id: str) -> bool.\n- hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder): def exists(self) -> bool.\n- hscaffold.model.core.config.harness.config.config.HarnessConfig: config.git.development_branch.\n\nTICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n\ndef __init__(self, root: Path, config: HarnessConfig, done: Optional[DoneTickets] = None, record: Optional[TicketRunRecord] = None, logger: Optional[Logger] = None) -> None\n- done defaults to DoneTickets(root, config.git.development_branch).\n- record defaults to TicketRunRecord(root).\n\nasync def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> Dict[str, TicketState]\n- Returns one entry per record of kind BoardItemKind.TICKET, keyed by roadmap_id. Phase and epic records are left out.\n- For each ticket: when cache.state_of(id) is not None, that state. Otherwise the first rule that holds:\n  1. id in await done.merged() gives DONE.\n  2. id in done.finished(), or await record.complete(id), gives IN_REVIEW.\n  3. await record.started(id) gives RUNNING.\n  4. TicketPlanFile(root / TICKETS_FOLDER / id).exists() gives PLANNED.\n  5. Every id of blocked_by in merged | finished gives READY.\n  6. Otherwise BACKLOG.\n- merged and finished are read once per call.\n- Nothing is written, and nothing is raised for a ticket with no folder.\n- The caller passes an empty BoardCache() when no project-management tool is configured.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the worktree and pull request links of the tickets",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/view/link/test_link.py",
      "tests/module/board/view/link/stand_in_host.py"
    ],
    "brief": "Write the tests of `TicketLinkReader`, which reads each ticket's branch and worktree from Git and its pull request and checks from the Git host adapter. The interface is pinned in `interface`. The pages are:\n- UC-F6-03, main flow 4 and the error flows 4a and A5: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- S-F6-01, the Partial and Plain Git states: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- The Git host interface (`find_pull_request`, `get_pull_request`, `check_status`): docs/technical/interfaces/git-host.md\n- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md\n- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md\n\nUse a real Git repository in tmp_path, with branches such as `feature/T6.03` and a linked worktree. `stand_in_host.py` holds one class, a `GitHostAdapter` subclass that answers from data given to its constructor and can raise `SEGitHostUnreachableError`. Look at the existing Git host stand-ins in `tests/` for the abstract methods to fill.\n\nCover these cases:\n- a found pull request with its failed checks counted;\n- no pull request;\n- a `Degradation` giving `unknown`;\n- an unreachable host giving every cell `unknown` and exactly one warning naming the adapter's ID;\n- plain Git giving `plain-git` with the branch and no host call;\n- a ticket with no branch;\n- the worktree path relative to the root, with `/`;\n- no Git repository giving empty links and no error.\n\nCoroutines run through `asyncio.run`. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Model it returns: hscaffold.model.module.board.view.link.link.BoardLink, frozen, kebab-case aliases.\n- Fields: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=PullRequestCell.NONE, checks_failed: int=0.\n- FOUND needs a pull_request, the other cells none, and PLAIN_GIT a branch.\n- hscaffold.model.module.board.view.enums.PullRequestCell(StrEnum): FOUND=\"found\", NONE=\"none\", PLAIN_GIT=\"plain-git\", UNKNOWN=\"unknown\".\n\nExisting names it is built on:\n- hscaffold.extension.adapter.git.host.GitHostAdapter: ID; def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]; def check_status(self, ref: str) -> Union[List[CheckRun], Degradation].\n- hscaffold.model.extension.adapter.git.pull.request.request.PullRequest: number, address, head, base, state.\n- hscaffold.model.extension.adapter.git.run.check.run.CheckRun: name, state: CheckState.\n- hscaffold.model.extension.adapter.git.enums.CheckState.FAILURE.\n- The family hscaffold.model.extension.adapter.git.exception.SEGitHostError and its SEGitHostUnreachableError.\n- hscaffold.core.git.process.process.GitProcess: await call(args: List[str], folder: Path) -> str, raising hscaffold.core.git.exception.SEGitError.\n- hscaffold.module.board.branch.ticket.ticket.BranchTicket: def of_branch(self, name: str) -> Optional[str].\n\nModule hscaffold.module.board.view.link.link: class TicketLinkReader.\n\nUNREACHABLE_LINE: ClassVar[str] = \"The Git host {adapter} could not be read: the pull request cells are unknown.\"\n\ndef __init__(self, root: Path, host: Optional[GitHostAdapter], plain_git: bool, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n\nasync def links(self, tickets: Sequence[str]) -> Tuple[Dict[str, BoardLink], List[str]]\n- Returns one BoardLink per ticket id given, and the warnings.\n- It reads the worktrees with git worktree list --porcelain and the local branches with git for-each-ref --format=%(refname:short) refs/heads/, through GitProcess in root.\n- A ticket's branch is the first branch whose BranchTicket().of_branch(name) is the ticket, preferring a branch that has a worktree.\n- The worktree is os.path.relpath(worktree, root) written with /. The main checkout is never a ticket's worktree.\n- A ticket with no branch gets BoardLink(), with cell NONE.\n- With plain_git, a ticket with a branch gets cell PLAIN_GIT and its branch, and the host is never called.\n- With host None and not plain_git, the cell is NONE, with branch and worktree.\n- Otherwise host.find_pull_request(branch):\n  - A PullRequest gives cell FOUND with pull_request=number, and checks_failed = the CheckRuns of host.check_status(pr.head) in CheckState.FAILURE, or 0 when that is a Degradation.\n  - None gives NONE.\n  - A Degradation gives UNKNOWN.\n  - Any SEGitHostError gives UNKNOWN for that ticket and every later one, with no further host call, and one warning UNREACHABLE_LINE.format(adapter=host.ID), logged at WARNING.\n- An SEGitError, for no repository, gives no branches and no worktrees, logged at WARNING. links() raises nothing.\n- Nothing is written.\n\nThe no-dictionary change, asked by the person: a publicly exposed method never returns a raw dictionary (`Dict[...]`, `Mapping[...]`, nor a tuple holding one); it returns a Pydantic model. `links` now returns a `LinkReading`, one `LinkEntry` per ticket id in their order, and its warnings. Change the tests of `tests/module/board/view/link/test_link.py` to read a link with `link_of` and the warnings with `.warnings`, keeping every case they check now. Where this differs from the interface above, the no-dictionary change wins. Change no other file (TKT-19).\n\nThe models and signatures of the no-dictionary change:\nPackage hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).\n\nEvery model has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.\n- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).\n- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.\n- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.\n\n2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.\n- entries: List[StateEntry] = []; None becomes [].\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.\n- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.\n- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.\n- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.\n\n3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.\n- roadmap_id: str, required, validated as StateEntry.roadmap_id is.\n- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.\n- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.\n\n4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.\n- entries: List[LinkEntry] = []; None becomes [].\n- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.\n- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.\n- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.\n\n5. The readers and the builder use them (hscaffold.module.board.view):\n- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.\n- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.\n- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).\n- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.\n- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.",
    "done_when": "`uv run pytest tests/module/board/view/link -n 2` collects the tests and fails only because `hscaffold.module.board.view.link.link` and the board view models do not exist yet. `uv run pytest tests/convention -n 2` passes. After the no-dictionary change, the tests fail only because the models it names do not exist yet or the readers still return dictionaries.",
    "interface": "Model it returns: hscaffold.model.module.board.view.link.link.BoardLink, frozen, kebab-case aliases.\n- Fields: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=PullRequestCell.NONE, checks_failed: int=0.\n- FOUND needs a pull_request, the other cells none, and PLAIN_GIT a branch.\n- hscaffold.model.module.board.view.enums.PullRequestCell(StrEnum): FOUND=\"found\", NONE=\"none\", PLAIN_GIT=\"plain-git\", UNKNOWN=\"unknown\".\n\nExisting names it is built on:\n- hscaffold.extension.adapter.git.host.GitHostAdapter: ID; def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]; def check_status(self, ref: str) -> Union[List[CheckRun], Degradation].\n- hscaffold.model.extension.adapter.git.pull.request.request.PullRequest: number, address, head, base, state.\n- hscaffold.model.extension.adapter.git.run.check.run.CheckRun: name, state: CheckState.\n- hscaffold.model.extension.adapter.git.enums.CheckState.FAILURE.\n- The family hscaffold.model.extension.adapter.git.exception.SEGitHostError and its SEGitHostUnreachableError.\n- hscaffold.core.git.process.process.GitProcess: await call(args: List[str], folder: Path) -> str, raising hscaffold.core.git.exception.SEGitError.\n- hscaffold.module.board.branch.ticket.ticket.BranchTicket: def of_branch(self, name: str) -> Optional[str].\n\nModule hscaffold.module.board.view.link.link: class TicketLinkReader.\n\nUNREACHABLE_LINE: ClassVar[str] = \"The Git host {adapter} could not be read: the pull request cells are unknown.\"\n\ndef __init__(self, root: Path, host: Optional[GitHostAdapter], plain_git: bool, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n\nasync def links(self, tickets: Sequence[str]) -> Tuple[Dict[str, BoardLink], List[str]]\n- Returns one BoardLink per ticket id given, and the warnings.\n- It reads the worktrees with git worktree list --porcelain and the local branches with git for-each-ref --format=%(refname:short) refs/heads/, through GitProcess in root.\n- A ticket's branch is the first branch whose BranchTicket().of_branch(name) is the ticket, preferring a branch that has a worktree.\n- The worktree is os.path.relpath(worktree, root) written with /. The main checkout is never a ticket's worktree.\n- A ticket with no branch gets BoardLink(), with cell NONE.\n- With plain_git, a ticket with a branch gets cell PLAIN_GIT and its branch, and the host is never called.\n- With host None and not plain_git, the cell is NONE, with branch and worktree.\n- Otherwise host.find_pull_request(branch):\n  - A PullRequest gives cell FOUND with pull_request=number, and checks_failed = the CheckRuns of host.check_status(pr.head) in CheckState.FAILURE, or 0 when that is a Degradation.\n  - None gives NONE.\n  - A Degradation gives UNKNOWN.\n  - Any SEGitHostError gives UNKNOWN for that ticket and every later one, with no further host call, and one warning UNREACHABLE_LINE.format(adapter=host.ID), logged at WARNING.\n- An SEGitError, for no repository, gives no branches and no worktrees, logged at WARNING. links() raises nothing.\n- Nothing is written.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the --sync refresh of the board cache",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/view/sync/test_sync.py",
      "tests/module/board/view/sync/stand_in_tool.py"
    ],
    "brief": "Write the tests of `BoardSync`, which reads the cards of the project-management tool (`list_items`) and writes them into the untracked board cache. With `--sync`, it is the one thing `hscaffold board` writes. The interface is pinned in `interface`. The pages are:\n- UC-F6-03, flow 3 and error flow 3a: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md\n- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md\n- The project-management tool interface (`list_items`): docs/technical/interfaces/pm-tool.md\n\n`stand_in_tool.py` holds one `ProjectToolAdapter` subclass that answers `list_items` from given items or raises a given `SEProjectToolError`. Read `tests/module/board/move/stand_in_tool.py` for the abstract methods; you may subclass it instead of writing them again. Use a real Git folder in tmp_path for `BoardCacheFile`.\n\nCover these cases:\n- the fresh cache holds one entry per item with its column and closed flag, and keeps the old pending moves;\n- it is written to `<git-dir>/hscaffold/board-items.json`, and `git status --porcelain` stays unchanged;\n- an unreachable tool gives `None`, leaves the old cache file untouched and raises nothing;\n- an unwritable cache still gives the fresh cache.\n\nFollow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Existing names it is built on:\n- hscaffold.extension.adapter.pm.tool.ProjectToolAdapter: ID; def list_items(self) -> List[BoardItem].\n- hscaffold.model.extension.adapter.pm.board.item.item.BoardItem: roadmap_id, kind, title, tool_id, column: Optional[TicketState], closed: bool.\n- hscaffold.model.extension.adapter.pm.exception.SEProjectToolError, the family base.\n- hscaffold.model.module.board.cache.cache.BoardCache: entries: List[CacheEntry], pending: List[PendingMove].\n- hscaffold.model.module.board.cache.entry.entry.CacheEntry: roadmap_id, column, closed.\n- hscaffold.module.board.move.cache.cache.BoardCacheFile(root): def path(self) -> Path; def read(self) -> BoardCache; def write(self, cache: BoardCache) -> None, which raises hscaffold.module.board.move.exception.SEBoardMoveCacheUnwritable.\n\nModule hscaffold.module.board.view.sync.sync: class BoardSync.\n\ndef __init__(self, adapter: ProjectToolAdapter, cache_file: BoardCacheFile, logger: Optional[Logger] = None) -> None\n\ndef sync(self, cache: BoardCache) -> Optional[BoardCache]\n- Calls adapter.list_items() once.\n- On SEProjectToolError it logs at WARNING with type(error).__name__ and returns None. Nothing is written then.\n- Otherwise it builds BoardCache(entries=[CacheEntry(roadmap_id=item.roadmap_id, column=item.column, closed=item.closed) ...], pending=cache.pending), keeping the first item of a roadmap id seen twice.\n- It writes the cache with cache_file.write. On SEBoardMoveCacheUnwritable it logs at WARNING and still returns the fresh cache.\n- It returns the fresh cache and raises nothing.\n- No credential or item content is logged.",
    "done_when": "`uv run pytest tests/module/board/view/sync -n 2` collects the tests and fails only because `hscaffold.module.board.view.sync.sync` does not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Existing names it is built on:\n- hscaffold.extension.adapter.pm.tool.ProjectToolAdapter: ID; def list_items(self) -> List[BoardItem].\n- hscaffold.model.extension.adapter.pm.board.item.item.BoardItem: roadmap_id, kind, title, tool_id, column: Optional[TicketState], closed: bool.\n- hscaffold.model.extension.adapter.pm.exception.SEProjectToolError, the family base.\n- hscaffold.model.module.board.cache.cache.BoardCache: entries: List[CacheEntry], pending: List[PendingMove].\n- hscaffold.model.module.board.cache.entry.entry.CacheEntry: roadmap_id, column, closed.\n- hscaffold.module.board.move.cache.cache.BoardCacheFile(root): def path(self) -> Path; def read(self) -> BoardCache; def write(self, cache: BoardCache) -> None, which raises hscaffold.module.board.move.exception.SEBoardMoveCacheUnwritable.\n\nModule hscaffold.module.board.view.sync.sync: class BoardSync.\n\ndef __init__(self, adapter: ProjectToolAdapter, cache_file: BoardCacheFile, logger: Optional[Logger] = None) -> None\n\ndef sync(self, cache: BoardCache) -> Optional[BoardCache]\n- Calls adapter.list_items() once.\n- On SEProjectToolError it logs at WARNING with type(error).__name__ and returns None. Nothing is written then.\n- Otherwise it builds BoardCache(entries=[CacheEntry(roadmap_id=item.roadmap_id, column=item.column, closed=item.closed) ...], pending=cache.pending), keeping the first item of a roadmap id seen twice.\n- It writes the cache with cache_file.write. On SEBoardMoveCacheUnwritable it logs at WARNING and still returns the fresh cache.\n- It returns the fresh cache and raises nothing.\n- No credential or item content is logged.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the advice lines of the board",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/view/advice/test_advice.py",
      "tests/module/board/view/advice/stand_in_rule.py"
    ],
    "brief": "Write the tests of `BoardAdvice`, the advice lines that end the screen, at most three. The interface is pinned in `interface`. The lines are:\n- the Ready tickets the start rule accepts now;\n- the In review tickets whose checks failed, each with its pull request;\n- the merged tickets whose worktree is still there.\n\nThe pages are:\n- UC-F6-03, flow 6: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- S-F6-01, the Next block: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- BR-F5-08: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n\n`stand_in_rule.py` holds one `StartRule` subclass whose `judge` returns given verdicts.\n\nCover these cases:\n- each line alone;\n- the three lines in order;\n- an empty line left out;\n- one and several ready tickets (it/them);\n- a Ready ticket held for another reason left out;\n- the review line naming `PR #<n>` (acceptance criterion 7 of TICKET.md);\n- never more than three lines.\n\nCoroutines run through `asyncio.run`. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Models it reads, from hscaffold.model.module.board.view:\n- .phase.phase.BoardPhaseBlock: roadmap_id, title, tickets: List[BoardTicketLine]; def in_state(self, state: TicketState) -> List[BoardTicketLine].\n- .ticket.ticket.BoardTicketLine: roadmap_id, title, state: TicketState, assignee, blocked_by, link: BoardLink.\n- .link.link.BoardLink: worktree: Optional[str], branch, pull_request: Optional[int], cell: PullRequestCell, checks_failed: int.\n- .enums.PullRequestCell: FOUND=\"found\", NONE, PLAIN_GIT, UNKNOWN.\n\nExisting names it is built on:\n- hscaffold.module.ticket.start.rule.rule.StartRule(root, config): PLAN_REASON: ClassVar[str] = \"The plan of {ticket} is not approved.\"; async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict.\n- hscaffold.model.module.ticket.start.verdict.verdict.StartVerdict: ticket, state: StartState, reasons: List[str].\n- hscaffold.model.module.ticket.start.enums.StartState.READY.\n- hscaffold.model.module.ticket.row.row.RoadmapTicketRow.\n- hscaffold.model.core.config.harness.config.config.HarnessConfig.\n\nModule hscaffold.module.board.view.advice.advice: class BoardAdvice.\n\nClassVars:\n- READY_LINE: ClassVar[str] = \"Ready now: {tickets} (the start rule accepts {pronoun}). Plan with: hscaffold ticket plan {first}\"\n- REVIEW_LINE: ClassVar[str] = \"In review, checks failed: {tickets}\"\n- MERGED_LINE: ClassVar[str] = \"Merged, worktree still there: {count}. Free them with: hscaffold board prune\"\n- LINES_MAX: ClassVar[int] = 3\n\ndef __init__(self, root: Path, config: HarnessConfig, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None\n- rule defaults to StartRule(root, config).\n\nasync def lines(self, phases: Sequence[BoardPhaseBlock], rows: Mapping[str, RoadmapTicketRow]) -> List[str]\n- Ready: for each READY ticket of the phases, in order, that has a row: verdict = await rule.judge(row, [], set()).\n  - The ticket is accepted when verdict.state is StartState.READY, or when verdict.reasons == [StartRule.PLAN_REASON.format(ticket=id)].\n  - The line is READY_LINE with tickets = \", \".join(accepted ids), pronoun = \"it\" for one and \"them\" for several, and first = the first accepted id.\n- Review: the IN_REVIEW tickets whose link.cell is FOUND and link.checks_failed > 0. The line is REVIEW_LINE with tickets = \"; \".join(f\"{id}, PR #{link.pull_request}\").\n- Merged: the DONE tickets whose link.worktree is not None. The line is MERGED_LINE with count = their number.\n- Returns the lines that apply, in the order ready, review, merged, at most LINES_MAX, and raises nothing.",
    "done_when": "`uv run pytest tests/module/board/view/advice -n 2` collects the tests and fails only because `hscaffold.module.board.view.advice.advice` and the board view models do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Models it reads, from hscaffold.model.module.board.view:\n- .phase.phase.BoardPhaseBlock: roadmap_id, title, tickets: List[BoardTicketLine]; def in_state(self, state: TicketState) -> List[BoardTicketLine].\n- .ticket.ticket.BoardTicketLine: roadmap_id, title, state: TicketState, assignee, blocked_by, link: BoardLink.\n- .link.link.BoardLink: worktree: Optional[str], branch, pull_request: Optional[int], cell: PullRequestCell, checks_failed: int.\n- .enums.PullRequestCell: FOUND=\"found\", NONE, PLAIN_GIT, UNKNOWN.\n\nExisting names it is built on:\n- hscaffold.module.ticket.start.rule.rule.StartRule(root, config): PLAN_REASON: ClassVar[str] = \"The plan of {ticket} is not approved.\"; async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict.\n- hscaffold.model.module.ticket.start.verdict.verdict.StartVerdict: ticket, state: StartState, reasons: List[str].\n- hscaffold.model.module.ticket.start.enums.StartState.READY.\n- hscaffold.model.module.ticket.row.row.RoadmapTicketRow.\n- hscaffold.model.core.config.harness.config.config.HarnessConfig.\n\nModule hscaffold.module.board.view.advice.advice: class BoardAdvice.\n\nClassVars:\n- READY_LINE: ClassVar[str] = \"Ready now: {tickets} (the start rule accepts {pronoun}). Plan with: hscaffold ticket plan {first}\"\n- REVIEW_LINE: ClassVar[str] = \"In review, checks failed: {tickets}\"\n- MERGED_LINE: ClassVar[str] = \"Merged, worktree still there: {count}. Free them with: hscaffold board prune\"\n- LINES_MAX: ClassVar[int] = 3\n\ndef __init__(self, root: Path, config: HarnessConfig, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None\n- rule defaults to StartRule(root, config).\n\nasync def lines(self, phases: Sequence[BoardPhaseBlock], rows: Mapping[str, RoadmapTicketRow]) -> List[str]\n- Ready: for each READY ticket of the phases, in order, that has a row: verdict = await rule.judge(row, [], set()).\n  - The ticket is accepted when verdict.state is StartState.READY, or when verdict.reasons == [StartRule.PLAN_REASON.format(ticket=id)].\n  - The line is READY_LINE with tickets = \", \".join(accepted ids), pronoun = \"it\" for one and \"them\" for several, and first = the first accepted id.\n- Review: the IN_REVIEW tickets whose link.cell is FOUND and link.checks_failed > 0. The line is REVIEW_LINE with tickets = \"; \".join(f\"{id}, PR #{link.pull_request}\").\n- Merged: the DONE tickets whose link.worktree is not None. The line is MERGED_LINE with count = their number.\n- Returns the lines that apply, in the order ready, review, merged, at most LINES_MAX, and raises nothing.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the builder of the phase blocks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/view/screen/test_screen.py"
    ],
    "brief": "Write the tests of `BoardScreenBuilder`, which turns the roadmap's board records, the states, the links and the claims into one block per phase. The interface is pinned in `interface`. The pages are:\n- BR-F6-05 (one item per phase, epic and ticket): docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md\n- S-F6-01 (phase line, column line, ticket line with its assignee): docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- UC-F6-03, alternative flow A2 (`--phase <id>`): docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md\n\nCover these cases:\n- the phases in record order, each with its tickets;\n- epics left out of the lines;\n- a ticket with no state is backlog;\n- an assignee from a live claim, none from a released claim;\n- blocked_by keeping only the prerequisites not done;\n- a missing link is `BoardLink()`;\n- a phase filter keeping one phase;\n- an unknown phase giving an empty list.\n\nBuild real `BoardRecord`, `ClaimRegister` and `ClaimRecord` models. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Models it builds, from hscaffold.model.module.board.view. All are frozen, forbid extra keys and have kebab-case aliases:\n- .link.link.BoardLink: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=PullRequestCell.NONE, checks_failed: int=0.\n- .ticket.ticket.BoardTicketLine: roadmap_id: str, title: str, state: TicketState, assignee: Optional[str]=None, blocked_by: List[str]=[], link: BoardLink=BoardLink().\n- .phase.phase.BoardPhaseBlock: roadmap_id: str (P<n>), title: str, tickets: List[BoardTicketLine]=[].\n\nExisting names it is built on:\n- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind: BoardItemKind (PHASE, EPIC, TICKET), title, parent, blocked_by: List[str], milestone. BoardOutline gives a ticket the milestone f\"P{n}\".\n- hscaffold.model.module.board.claim.register.register.ClaimRegister: claims: List[ClaimRecord].\n- hscaffold.model.module.board.claim.record.record.ClaimRecord: ticket, person, release_reason: Optional[ClaimReleaseReason].\n- hscaffold.model.extension.adapter.pm.enums.TicketState.\n\nModule hscaffold.module.board.view.screen.screen: class BoardScreenBuilder.\n\ndef __init__(self, logger: Optional[Logger] = None) -> None\n\ndef phases(self, records: Sequence[BoardRecord], states: Mapping[str, TicketState], links: Mapping[str, BoardLink], claims: ClaimRegister, phase: Optional[str] = None) -> List[BoardPhaseBlock]\n- One block per PHASE record, in record order, with BoardPhaseBlock(roadmap_id=record.roadmap_id, title=record.title).\n- Its tickets are the TICKET records whose milestone is the phase id, in record order.\n- Each line is BoardTicketLine with:\n  - roadmap_id, title and state = states.get(id, TicketState.BACKLOG);\n  - assignee = the person of the first claim whose ticket is the id and whose release_reason is None, else None;\n  - blocked_by = the record's blocked_by whose state in states is not DONE;\n  - link = links.get(id, BoardLink()).\n- With phase set, only the block of that id is returned, or [] when no phase has it.\n- It raises nothing and writes nothing.\n\nThe no-dictionary change, asked by the person: a publicly exposed method never returns a raw dictionary (`Dict[...]`, `Mapping[...]`, nor a tuple holding one); it returns a Pydantic model. `BoardScreenBuilder.phases` now takes a `BoardStates` and a `LinkReading`. Change the tests of `tests/module/board/view/screen/test_screen.py` to build them from `StateEntry` and `LinkEntry`, never a dictionary, keeping every case, the default BACKLOG state and the empty link included. Where this differs from the interface above, the no-dictionary change wins. Change no other file (TKT-19).\n\nThe models and signatures of the no-dictionary change:\nPackage hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).\n\nEvery model has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.\n- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).\n- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.\n- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.\n\n2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.\n- entries: List[StateEntry] = []; None becomes [].\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.\n- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.\n- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.\n- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.\n\n3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.\n- roadmap_id: str, required, validated as StateEntry.roadmap_id is.\n- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.\n- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.\n\n4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.\n- entries: List[LinkEntry] = []; None becomes [].\n- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.\n- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.\n- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.\n\n5. The readers and the builder use them (hscaffold.module.board.view):\n- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.\n- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.\n- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).\n- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.\n- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.",
    "done_when": "`uv run pytest tests/module/board/view/screen -n 2` collects the tests and fails only because `hscaffold.module.board.view.screen.screen` and the board view models do not exist yet. `uv run pytest tests/convention -n 2` passes. After the no-dictionary change, the tests fail only because the models it names do not exist yet or the readers still return dictionaries.",
    "interface": "Models it builds, from hscaffold.model.module.board.view. All are frozen, forbid extra keys and have kebab-case aliases:\n- .link.link.BoardLink: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=PullRequestCell.NONE, checks_failed: int=0.\n- .ticket.ticket.BoardTicketLine: roadmap_id: str, title: str, state: TicketState, assignee: Optional[str]=None, blocked_by: List[str]=[], link: BoardLink=BoardLink().\n- .phase.phase.BoardPhaseBlock: roadmap_id: str (P<n>), title: str, tickets: List[BoardTicketLine]=[].\n\nExisting names it is built on:\n- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind: BoardItemKind (PHASE, EPIC, TICKET), title, parent, blocked_by: List[str], milestone. BoardOutline gives a ticket the milestone f\"P{n}\".\n- hscaffold.model.module.board.claim.register.register.ClaimRegister: claims: List[ClaimRecord].\n- hscaffold.model.module.board.claim.record.record.ClaimRecord: ticket, person, release_reason: Optional[ClaimReleaseReason].\n- hscaffold.model.extension.adapter.pm.enums.TicketState.\n\nModule hscaffold.module.board.view.screen.screen: class BoardScreenBuilder.\n\ndef __init__(self, logger: Optional[Logger] = None) -> None\n\ndef phases(self, records: Sequence[BoardRecord], states: Mapping[str, TicketState], links: Mapping[str, BoardLink], claims: ClaimRegister, phase: Optional[str] = None) -> List[BoardPhaseBlock]\n- One block per PHASE record, in record order, with BoardPhaseBlock(roadmap_id=record.roadmap_id, title=record.title).\n- Its tickets are the TICKET records whose milestone is the phase id, in record order.\n- Each line is BoardTicketLine with:\n  - roadmap_id, title and state = states.get(id, TicketState.BACKLOG);\n  - assignee = the person of the first claim whose ticket is the id and whose release_reason is None, else None;\n  - blocked_by = the record's blocked_by whose state in states is not DONE;\n  - link = links.get(id, BoardLink()).\n- With phase set, only the block of that id is returned, or [] when no phase has it.\n- It raises nothing and writes nothing.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the board flow: build, sync, degrade and print",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/view/view/conftest.py",
      "tests/module/board/view/view/helpers.py",
      "tests/module/board/view/view/stand_in_host.py",
      "tests/module/board/view/view/stand_in_tool.py",
      "tests/module/board/view/view/test_show.py",
      "tests/module/board/view/view/test_degraded.py"
    ],
    "brief": "Write the tests of `BoardView`, the flow of `hscaffold board`. It loads `harness.yaml`, reads the roadmap, the cache and the claims, syncs when asked, reads the links, builds the screen and the advice, and prints the screen or its JSON. The interface is pinned in `interface`. These tests carry the acceptance criteria 1, 4, 5, 6, 8, 9 and 10 of docs/tickets/T6.03/TICKET.md, and the Loading and Error states of the screen.\n\nThe pages are:\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md\n- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n- REQ-T04-06: docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md\n- REQ-T09-03: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md\n- The performance budget, NFR-PERF-06: docs/specs/05-non-functional/performance.md\n\nThe fixtures:\n- `conftest.py` builds a real Git repository in tmp_path with a `harness.yaml`, as in `tests/module/board/move/conftest.py`.\n- It writes a sample roadmap: phase pages under the roadmap phases folder and the ticket graph, which `BoardOutline` and `Roadmap` read.\n- It can also write a board cache, claims and ticket folders.\n- `stand_in_host.py` and `stand_in_tool.py` each hold one stand-in adapter class, given to the constructor. The tool can fail `list_items` with an `SEProjectToolError`.\n- The console is `TerminalConsole(ModeProbe(environment={}, stdout=io.StringIO(), plain=True))`.\n\nCover these cases:\n- each ticket under its column, with each phase's counts;\n- no tool gives the no-tool line, columns from the files and the cache ignored;\n- `--sync` prints `Syncing the board with <tool>...` and the screen is live;\n- `--sync` with the tool down gives the cached screen, a warning giving the age (set the cache file's mtime two days back) and exit 0;\n- the Git host down gives `PR unknown` and a warning naming the adapter;\n- plain Git gives `PR none (plain Git), branch <b>`;\n- no phase page gives the empty line and exit 0;\n- a malformed roadmap gives the error line and exit 1;\n- an unknown `--phase` gives exit 2;\n- `--phase` keeps one phase;\n- `--json` prints the kebab-case JSON of `BoardScreen`;\n- without `--sync`, `list_items` is never called;\n- `git status --porcelain` is unchanged after every run;\n- `entry` with a subcommand does nothing and does not call `leave`, and `entry` with none calls `leave(0)`.\n\nCoroutines run through `asyncio.run`. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Models, in hscaffold.model.module.board.view:\n- .enums: BoardDataSource CACHE=\"cache\", FILES=\"files\", LIVE=\"live\"; PullRequestCell FOUND=\"found\", NONE=\"none\", PLAIN_GIT=\"plain-git\", UNKNOWN=\"unknown\".\n- .screen.screen.BoardScreen: project: str, tool: Optional[str]=None, source: BoardDataSource=FILES, data_age_s: Optional[int]=None, tool_unread: bool=False, phases: List[BoardPhaseBlock]=[], warnings: List[str]=[], advice: List[str]=[] (at most 3).\n- .phase.phase.BoardPhaseBlock, .ticket.ticket.BoardTicketLine and .link.link.BoardLink: as named in the classes below.\n\nCollaborators it uses, each in its own module:\n- hscaffold.module.board.view.state.state.TicketStateReader(root, config): async states(records, cache) -> Dict[str, TicketState].\n- hscaffold.module.board.view.link.link.TicketLinkReader(root, host: Optional[GitHostAdapter], plain_git: bool): async links(tickets) -> Tuple[Dict[str, BoardLink], List[str]]. Its warning is \"The Git host {adapter} could not be read: the pull request cells are unknown.\"\n- hscaffold.module.board.view.sync.sync.BoardSync(adapter, cache_file): sync(cache) -> Optional[BoardCache], None when the tool cannot be read.\n- hscaffold.module.board.view.advice.advice.BoardAdvice(root, config, rule): async lines(phases, rows) -> List[str].\n- hscaffold.module.board.view.screen.screen.BoardScreenBuilder(): phases(records, states, links, claims, phase) -> List[BoardPhaseBlock].\n- hscaffold.core.terminal.output.view.board.board.BoardScreenView(console): display(screen). Its lines: NO_TOOL_LINE \"No project-management tool is configured. Columns are computed from the files.\", EMPTY_LINE \"The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create.\", TOOL_UNREAD_LINE \"{tool} could not be read. Showing the cache, {age} old.\", age \"2 days\" for 172800 s, PLAIN_GIT_CELL \"PR none (plain Git), branch {branch}\" and UNKNOWN_CELL \"PR unknown\".\n- Existing: hscaffold.module.board.flow.BoardFlow(root, console) with harness() -> HarnessConfig, which raises SEBoardConfigRefused or SEBoardModuleOff; hscaffold.module.board.board.outline.outline.BoardOutline(root) with records() -> List[BoardRecord], which raises SEBoardCreationRoadmapMissing or SEBoardCreationRoadmapMalformed (hscaffold.module.board.board.exception), and with .roadmap.rows() -> List[RoadmapTicketRow]; hscaffold.module.board.move.cache.cache.BoardCacheFile(root); hscaffold.module.board.claim.file.file.ClaimFile(root).read() -> ClaimRegister; hscaffold.module.board.column.column.BoardColumn().mapping(config); hscaffold.extension.adapter.lookup.lookup.AdapterLookup with project_tool(config, mapping) and git_host(config), which raise SERegistryError; hscaffold.core.exception.enums.ExitCode SUCCESS=0, FAILURE=1, USAGE=2; hscaffold.model.core.config.pm.enums.ProjectManagementTool.NONE; hscaffold.model.core.config.git.enums.GitHost.PLAIN.\n\nModule hscaffold.module.board.view.view: class BoardView(BoardFlow).\n\nClassVars:\n- SYNC_LINE: ClassVar[str] = \"Syncing the board with {tool}...\"\n- ERROR_LINE: ClassVar[str] = \"The board cannot be read: no cache, no tool and no roadmap.\"\n- PHASE_LINE: ClassVar[str] = \"No phase {phase} in the roadmap.\"\n\ndef __init__(self, root: Path, plain: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, host: Optional[GitHostAdapter] = None, cache_file: Optional[BoardCacheFile] = None, outline: Optional[BoardOutline] = None, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None\n- console defaults to TerminalConsole(ModeProbe(plain=plain)).\n- adapter and host default to None: built from harness.yaml only when needed.\n- cache_file defaults to BoardCacheFile(root), outline to BoardOutline(root), and rule to None (BoardAdvice's default).\n\ndef entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None\n- When subcommand is not None, it logs at DEBUG and returns without calling leave.\n- Otherwise it calls leave(int(asyncio.run(self.show(sync, phase, as_json)))).\n\nasync def show(self, sync: bool = False, phase: Optional[str] = None, as_json: bool = False) -> ExitCode\n1. config = self.harness(). Its exceptions propagate, as in the other board commands.\n2. records = self.outline.records().\n   - SEBoardCreationRoadmapMissing: display BoardScreen(project=config.project.name, tool=...) with no phases, which prints the empty line, and return SUCCESS.\n   - SEBoardCreationRoadmapMalformed: console.line(LineKind.FAILED, ERROR_LINE), then console.line(LineKind.INFORMATION, error.cause), and return FAILURE.\n3. Tool:\n   - When config.project_management.tool is ProjectManagementTool.NONE: tool=None, cache=BoardCache(), source FILES, and the cache file is never read.\n   - Otherwise: tool = config.project_management.tool.value, cache = cache_file.read(), source CACHE when it has entries, else FILES. data_age_s = the whole seconds between now (UTC) and the cache file's mtime, None when the file is missing.\n   - With sync: console.line(LineKind.RUNNING, SYNC_LINE.format(tool=tool)); adapter = self.adapter or AdapterLookup().project_tool(config, BoardColumn().mapping(config)). An SERegistryError gives tool_unread=True and its cause as a warning. fresh = BoardSync(adapter, cache_file).sync(cache): None gives tool_unread=True and the cache kept; otherwise cache=fresh, source LIVE and data_age_s None.\n   - Without sync, the tool is never built or called.\n4. states = await TicketStateReader(root, config).states(records, cache).\n5. Host: plain_git = config.git.host is GitHost.PLAIN. host = self.host, or None when plain_git, or AdapterLookup().git_host(config). An SERegistryError gives a warning and host None. Then links, warnings = await TicketLinkReader(root, host, plain_git).links(the ticket ids).\n6. claims = ClaimFile(root).read(). An error of hscaffold.module.board.claim.exception gives ClaimRegister(), logged at WARNING.\n7. phases = BoardScreenBuilder().phases(records, states, links, claims, phase). When phase is given and phases is empty: console.line(LineKind.REFUSED, PHASE_LINE.format(phase=phase)), return USAGE.\n8. advice = await BoardAdvice(root, config, self.rule).lines(phases, {row.id: row for row in self.outline.roadmap.rows()}).\n9. screen = BoardScreen(project=config.project.name, tool=tool, source=source, data_age_s=data_age_s, tool_unread=tool_unread, phases=phases, warnings=warnings, advice=advice).\n10. With as_json: console.write(json.dumps(screen.model_dump(mode=\"json\", by_alias=True), indent=2, sort_keys=True)). Otherwise BoardScreenView(self.console).display(screen). Return SUCCESS.\n\nNo tracked file is ever written. The only write is the cache of step 3, in the Git folder.",
    "done_when": "`uv run pytest tests/module/board/view/view -n 2` collects the tests and fails only because `hscaffold.module.board.view.view` and what it uses do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Models, in hscaffold.model.module.board.view:\n- .enums: BoardDataSource CACHE=\"cache\", FILES=\"files\", LIVE=\"live\"; PullRequestCell FOUND=\"found\", NONE=\"none\", PLAIN_GIT=\"plain-git\", UNKNOWN=\"unknown\".\n- .screen.screen.BoardScreen: project: str, tool: Optional[str]=None, source: BoardDataSource=FILES, data_age_s: Optional[int]=None, tool_unread: bool=False, phases: List[BoardPhaseBlock]=[], warnings: List[str]=[], advice: List[str]=[] (at most 3).\n- .phase.phase.BoardPhaseBlock, .ticket.ticket.BoardTicketLine and .link.link.BoardLink: as named in the classes below.\n\nCollaborators it uses, each in its own module:\n- hscaffold.module.board.view.state.state.TicketStateReader(root, config): async states(records, cache) -> Dict[str, TicketState].\n- hscaffold.module.board.view.link.link.TicketLinkReader(root, host: Optional[GitHostAdapter], plain_git: bool): async links(tickets) -> Tuple[Dict[str, BoardLink], List[str]]. Its warning is \"The Git host {adapter} could not be read: the pull request cells are unknown.\"\n- hscaffold.module.board.view.sync.sync.BoardSync(adapter, cache_file): sync(cache) -> Optional[BoardCache], None when the tool cannot be read.\n- hscaffold.module.board.view.advice.advice.BoardAdvice(root, config, rule): async lines(phases, rows) -> List[str].\n- hscaffold.module.board.view.screen.screen.BoardScreenBuilder(): phases(records, states, links, claims, phase) -> List[BoardPhaseBlock].\n- hscaffold.core.terminal.output.view.board.board.BoardScreenView(console): display(screen). Its lines: NO_TOOL_LINE \"No project-management tool is configured. Columns are computed from the files.\", EMPTY_LINE \"The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create.\", TOOL_UNREAD_LINE \"{tool} could not be read. Showing the cache, {age} old.\", age \"2 days\" for 172800 s, PLAIN_GIT_CELL \"PR none (plain Git), branch {branch}\" and UNKNOWN_CELL \"PR unknown\".\n- Existing: hscaffold.module.board.flow.BoardFlow(root, console) with harness() -> HarnessConfig, which raises SEBoardConfigRefused or SEBoardModuleOff; hscaffold.module.board.board.outline.outline.BoardOutline(root) with records() -> List[BoardRecord], which raises SEBoardCreationRoadmapMissing or SEBoardCreationRoadmapMalformed (hscaffold.module.board.board.exception), and with .roadmap.rows() -> List[RoadmapTicketRow]; hscaffold.module.board.move.cache.cache.BoardCacheFile(root); hscaffold.module.board.claim.file.file.ClaimFile(root).read() -> ClaimRegister; hscaffold.module.board.column.column.BoardColumn().mapping(config); hscaffold.extension.adapter.lookup.lookup.AdapterLookup with project_tool(config, mapping) and git_host(config), which raise SERegistryError; hscaffold.core.exception.enums.ExitCode SUCCESS=0, FAILURE=1, USAGE=2; hscaffold.model.core.config.pm.enums.ProjectManagementTool.NONE; hscaffold.model.core.config.git.enums.GitHost.PLAIN.\n\nModule hscaffold.module.board.view.view: class BoardView(BoardFlow).\n\nClassVars:\n- SYNC_LINE: ClassVar[str] = \"Syncing the board with {tool}...\"\n- ERROR_LINE: ClassVar[str] = \"The board cannot be read: no cache, no tool and no roadmap.\"\n- PHASE_LINE: ClassVar[str] = \"No phase {phase} in the roadmap.\"\n\ndef __init__(self, root: Path, plain: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, host: Optional[GitHostAdapter] = None, cache_file: Optional[BoardCacheFile] = None, outline: Optional[BoardOutline] = None, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None\n- console defaults to TerminalConsole(ModeProbe(plain=plain)).\n- adapter and host default to None: built from harness.yaml only when needed.\n- cache_file defaults to BoardCacheFile(root), outline to BoardOutline(root), and rule to None (BoardAdvice's default).\n\ndef entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None\n- When subcommand is not None, it logs at DEBUG and returns without calling leave.\n- Otherwise it calls leave(int(asyncio.run(self.show(sync, phase, as_json)))).\n\nasync def show(self, sync: bool = False, phase: Optional[str] = None, as_json: bool = False) -> ExitCode\n1. config = self.harness(). Its exceptions propagate, as in the other board commands.\n2. records = self.outline.records().\n   - SEBoardCreationRoadmapMissing: display BoardScreen(project=config.project.name, tool=...) with no phases, which prints the empty line, and return SUCCESS.\n   - SEBoardCreationRoadmapMalformed: console.line(LineKind.FAILED, ERROR_LINE), then console.line(LineKind.INFORMATION, error.cause), and return FAILURE.\n3. Tool:\n   - When config.project_management.tool is ProjectManagementTool.NONE: tool=None, cache=BoardCache(), source FILES, and the cache file is never read.\n   - Otherwise: tool = config.project_management.tool.value, cache = cache_file.read(), source CACHE when it has entries, else FILES. data_age_s = the whole seconds between now (UTC) and the cache file's mtime, None when the file is missing.\n   - With sync: console.line(LineKind.RUNNING, SYNC_LINE.format(tool=tool)); adapter = self.adapter or AdapterLookup().project_tool(config, BoardColumn().mapping(config)). An SERegistryError gives tool_unread=True and its cause as a warning. fresh = BoardSync(adapter, cache_file).sync(cache): None gives tool_unread=True and the cache kept; otherwise cache=fresh, source LIVE and data_age_s None.\n   - Without sync, the tool is never built or called.\n4. states = await TicketStateReader(root, config).states(records, cache).\n5. Host: plain_git = config.git.host is GitHost.PLAIN. host = self.host, or None when plain_git, or AdapterLookup().git_host(config). An SERegistryError gives a warning and host None. Then links, warnings = await TicketLinkReader(root, host, plain_git).links(the ticket ids).\n6. claims = ClaimFile(root).read(). An error of hscaffold.module.board.claim.exception gives ClaimRegister(), logged at WARNING.\n7. phases = BoardScreenBuilder().phases(records, states, links, claims, phase). When phase is given and phases is empty: console.line(LineKind.REFUSED, PHASE_LINE.format(phase=phase)), return USAGE.\n8. advice = await BoardAdvice(root, config, self.rule).lines(phases, {row.id: row for row in self.outline.roadmap.rows()}).\n9. screen = BoardScreen(project=config.project.name, tool=tool, source=source, data_age_s=data_age_s, tool_unread=tool_unread, phases=phases, warnings=warnings, advice=advice).\n10. With as_json: console.write(json.dumps(screen.model_dump(mode=\"json\", by_alias=True), indent=2, sort_keys=True)). Otherwise BoardScreenView(self.console).display(screen). Return SUCCESS.\n\nNo tracked file is ever written. The only write is the cache of step 3, in the Git folder.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the hscaffold board command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/board/show/test_show.py"
    ],
    "brief": "Write the tests of `ShowCommand`. With `BoardCommand`, it makes `hscaffold board` (no subcommand) show the board with the options `--sync`, `--plain`, `--phase <id>` and `--json`, while `hscaffold board branches`, `prune`, `create` and `publish` keep working. The interface is pinned in `interface`. The pages are:\n- UC-F6-03 (`hscaffold board [--sync] [--plain] [--phase <id>] [--json]`): docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- REQ-T09-03: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md\n- The repository layout: docs/specs/03-technical/repository-layout.md\n\nUse the `repository` and `invoke` fixtures of `tests/command/board/conftest.py`, which apply to this sub-folder, with a `harness.yaml` (tool `none`, plain Git) and a small roadmap written into the repository.\n\nCover these cases:\n- `board` with no argument exits 0 and prints the board header and its tickets;\n- `board --plain` and `NO_COLOR=1` print no ESC byte (acceptance criteria 2 and 3 of TICKET.md);\n- `board --json` prints JSON;\n- `board --help` lists the four options and still lists `branches` and `prune`;\n- `board branches` does not print the board;\n- `git status --porcelain` is unchanged after `board`;\n- the help texts are written.\n\nFollow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Existing names it is built on:\n- hscaffold.command.lifecycle.lifecycle.LifecycleCommand: NAME, HELP; _roots() -> ScopeRoots(project, home); callback() -> Callable[..., None]; register(app: typer.Typer) -> None.\n- hscaffold.command.board.board.BoardCommand: NAME = \"board\"; HELP; register(app).\n\nCollaborator it calls: hscaffold.module.board.view.view.BoardView(root: Path, plain: bool = False, ...) with def entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None. entry shows the board and calls leave(code) only when subcommand is None.\n\nModule hscaffold.command.board.show.show: class ShowCommand(LifecycleCommand). It holds no logic: no branch, loop, try, with or comprehension.\n\nClassVars:\n- NAME: ClassVar[str] = \"board\"\n- HELP: ClassVar[str] = \"Show the board: per phase, each ticket under its column, with its worktree and pull request.\"\n- SYNC_HELP: ClassVar[str] = \"Recompute the columns from the project-management tool first, and refresh the local cache.\"\n- PLAIN_HELP: ClassVar[str] = \"Print plain text, with no colour, icon or box drawing.\"\n- PHASE_HELP: ClassVar[str] = \"Show only this phase, such as P6.\"\n- JSON_HELP: ClassVar[str] = \"Print the board as JSON for a script.\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: returns self.show.\n- def register(self, app: typer.Typer) -> None: app.callback(invoke_without_command=True, help=self.HELP)(self.show), on the board group.\n- def show(self, ctx: typer.Context, sync: Annotated[bool, typer.Option(\"--sync\", help=ShowCommand.SYNC_HELP)] = False, plain: Annotated[bool, typer.Option(\"--plain\", help=ShowCommand.PLAIN_HELP)] = False, phase: Annotated[Optional[str], typer.Option(\"--phase\", help=ShowCommand.PHASE_HELP)] = None, as_json: Annotated[bool, typer.Option(\"--json\", help=ShowCommand.JSON_HELP)] = False) -> None. Its body is a debug log, then BoardView(self._roots().project, plain).entry(ctx.invoked_subcommand, ctx.exit, sync, phase, as_json).\n\nhscaffold.command.board.board.BoardCommand changes:\n- It gains the attribute show (ShowCommand), built in __init__.\n- register builds the group with typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=False) and calls self.show.register(group) before the other commands.\n- HELP becomes \"Show the board, give each branch its verdict, and delete the ones that are done.\"\n- Everything else is unchanged.",
    "done_when": "`uv run pytest tests/command/board/show -n 2` collects the tests and fails only because `hscaffold.command.board.show.show` does not exist yet. `uv run pytest tests/command/board -n 2` still passes its existing tests. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Existing names it is built on:\n- hscaffold.command.lifecycle.lifecycle.LifecycleCommand: NAME, HELP; _roots() -> ScopeRoots(project, home); callback() -> Callable[..., None]; register(app: typer.Typer) -> None.\n- hscaffold.command.board.board.BoardCommand: NAME = \"board\"; HELP; register(app).\n\nCollaborator it calls: hscaffold.module.board.view.view.BoardView(root: Path, plain: bool = False, ...) with def entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None. entry shows the board and calls leave(code) only when subcommand is None.\n\nModule hscaffold.command.board.show.show: class ShowCommand(LifecycleCommand). It holds no logic: no branch, loop, try, with or comprehension.\n\nClassVars:\n- NAME: ClassVar[str] = \"board\"\n- HELP: ClassVar[str] = \"Show the board: per phase, each ticket under its column, with its worktree and pull request.\"\n- SYNC_HELP: ClassVar[str] = \"Recompute the columns from the project-management tool first, and refresh the local cache.\"\n- PLAIN_HELP: ClassVar[str] = \"Print plain text, with no colour, icon or box drawing.\"\n- PHASE_HELP: ClassVar[str] = \"Show only this phase, such as P6.\"\n- JSON_HELP: ClassVar[str] = \"Print the board as JSON for a script.\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: returns self.show.\n- def register(self, app: typer.Typer) -> None: app.callback(invoke_without_command=True, help=self.HELP)(self.show), on the board group.\n- def show(self, ctx: typer.Context, sync: Annotated[bool, typer.Option(\"--sync\", help=ShowCommand.SYNC_HELP)] = False, plain: Annotated[bool, typer.Option(\"--plain\", help=ShowCommand.PLAIN_HELP)] = False, phase: Annotated[Optional[str], typer.Option(\"--phase\", help=ShowCommand.PHASE_HELP)] = None, as_json: Annotated[bool, typer.Option(\"--json\", help=ShowCommand.JSON_HELP)] = False) -> None. Its body is a debug log, then BoardView(self._roots().project, plain).entry(ctx.invoked_subcommand, ctx.exit, sync, phase, as_json).\n\nhscaffold.command.board.board.BoardCommand changes:\n- It gains the attribute show (ShowCommand), built in __init__.\n- register builds the group with typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=False) and calls self.show.register(group) before the other commands.\n- HELP becomes \"Show the board, give each branch its verdict, and delete the ones that are done.\"\n- Everything else is unchanged.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Board view models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/board/view/__init__.py",
      "src/hscaffold/model/module/board/view/enums.py",
      "src/hscaffold/model/module/board/view/link/__init__.py",
      "src/hscaffold/model/module/board/view/link/link.py",
      "src/hscaffold/model/module/board/view/link/exception/__init__.py",
      "src/hscaffold/model/module/board/view/link/exception/board_link_exceptions.py",
      "src/hscaffold/model/module/board/view/ticket/__init__.py",
      "src/hscaffold/model/module/board/view/ticket/ticket.py",
      "src/hscaffold/model/module/board/view/ticket/exception/__init__.py",
      "src/hscaffold/model/module/board/view/ticket/exception/board_ticket_line_exceptions.py",
      "src/hscaffold/model/module/board/view/phase/__init__.py",
      "src/hscaffold/model/module/board/view/phase/phase.py",
      "src/hscaffold/model/module/board/view/phase/exception/__init__.py",
      "src/hscaffold/model/module/board/view/phase/exception/board_phase_block_exceptions.py",
      "src/hscaffold/model/module/board/view/screen/__init__.py",
      "src/hscaffold/model/module/board/view/screen/screen.py",
      "src/hscaffold/model/module/board/view/screen/exception/__init__.py",
      "src/hscaffold/model/module/board/view/screen/exception/board_screen_exceptions.py"
    ],
    "brief": "Write the Pydantic models of the board screen, exactly as `interface` pins them and as K01's tests in `tests/model/module/board/view/` check them. They follow AGENT.md, Pydantic models, Exceptions, Data and enums, File shape and Docstrings. Model the files on `src/hscaffold/model/module/board/record/record.py` and `cache/entry/entry.py`: Google docstrings, `Attributes:` listing every field and ClassVar, and messages through the `exception-and-log-messages` skill. Models never log and import only `hscaffold.model` and `hscaffold.core.exception`.\n\nThe pages are:\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md\n- The repository layout: docs/specs/03-technical/repository-layout.md\n\nChange no test. A test that seems wrong goes back to its owner (TKT-19).\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.board.view. These are Pydantic v2 models, never dataclasses, and they import only hscaffold.model and hscaffold.core.exception.\n\nEvery model:\n- has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True);\n- gives every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> that raises the field's own exception;\n- turns None into the field's default, refuses a bool where an int is expected, strips strings and refuses empty ones.\n\nEvery exception subclasses its model's base exception, which subclasses SEInvalidModelException of hscaffold.core.exception.base_exceptions. It is raised with (cause: str, action: str), as SEBoardRegisterInvalidUrl(f\"Invalid url: {value!r}.\", \"Must be a non-empty string.\") is. Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.enums\n- @unique class BoardDataSource(StrEnum): CACHE = \"cache\", FILES = \"files\", LIVE = \"live\".\n- @unique class PullRequestCell(StrEnum): FOUND = \"found\", NONE = \"none\", PLAIN_GIT = \"plain-git\", UNKNOWN = \"unknown\".\n\n2. hscaffold.model.module.board.view.link.link: class BoardLink(BaseModel), the worktree and pull request of one ticket.\n- CHECKS_FAILED_MIN: ClassVar[int] = 0\n- PULL_REQUEST_MIN: ClassVar[int] = 1\n- worktree: Optional[str] = None: the worktree folder, relative to the project root, written with /.\n- branch: Optional[str] = None\n- pull_request: Optional[int] = None: the number, at least PULL_REQUEST_MIN.\n- cell: PullRequestCell = PullRequestCell.NONE: a member or its exact value.\n- checks_failed: int = 0: at least CHECKS_FAILED_MIN.\n- @model_validator(mode=\"after\") validate_cell raises SEBoardLinkCellMismatch when FOUND has no pull_request, when another cell has a pull_request, or when PLAIN_GIT has no branch.\n- hscaffold.model.module.board.view.link.exception, file board_link_exceptions.py: SEInvalidBoardLinkException first, then SEBoardLinkCellMismatch, SEBoardLinkInvalidBranch, SEBoardLinkInvalidCell, SEBoardLinkInvalidChecksFailed, SEBoardLinkInvalidPullRequest, SEBoardLinkInvalidWorktree.\n\n3. hscaffold.model.module.board.view.ticket.ticket: class BoardTicketLine(BaseModel), one ticket of the screen.\n- TICKET_ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n- REQUIRED: ClassVar[Dict[str, str]] = {\"roadmap_id\": \"roadmap-id\", \"title\": \"title\", \"state\": \"state\"}. A @model_validator(mode=\"before\") validate_required sets a missing required field to None, so that its own validator refuses it.\n- roadmap_id: str: matches TICKET_ID_PATTERN.\n- title: str\n- state: TicketState, from hscaffold.model.extension.adapter.pm.enums: a member or its exact value.\n- assignee: Optional[str] = None\n- blocked_by: List[str] = []: ticket ids, each matching TICKET_ID_PATTERN.\n- link: BoardLink = BoardLink(): a BoardLink or its mapping.\n- hscaffold.model.module.board.view.ticket.exception, file board_ticket_line_exceptions.py: SEInvalidBoardTicketLineException first, then SEBoardTicketLineInvalidAssignee, SEBoardTicketLineInvalidBlockedBy, SEBoardTicketLineInvalidLink, SEBoardTicketLineInvalidRoadmapId, SEBoardTicketLineInvalidState, SEBoardTicketLineInvalidTitle.\n\n4. hscaffold.model.module.board.view.phase.phase: class BoardPhaseBlock(BaseModel), one phase block.\n- PHASE_ID_PATTERN: ClassVar[str] = r\"^P\\d+$\"\n- REQUIRED: ClassVar[Dict[str, str]] = {\"roadmap_id\": \"roadmap-id\", \"title\": \"title\"}\n- COLUMN_ORDER: ClassVar[List[TicketState]] = [TicketState.DONE, TicketState.RUNNING, TicketState.IN_REVIEW, TicketState.PLANNED, TicketState.READY, TicketState.BACKLOG]\n- roadmap_id: str: matches PHASE_ID_PATTERN.\n- title: str\n- tickets: List[BoardTicketLine] = []: lines or their mappings.\n- @model_validator(mode=\"after\") validate_tickets raises SEBoardPhaseBlockDuplicateTicket when two lines share a roadmap_id.\n- def in_state(self, state: TicketState) -> List[BoardTicketLine]: the lines in that state, in their order.\n- def columns(self) -> List[TicketState]: COLUMN_ORDER, keeping only the states that hold a line.\n- @property def done_count(self) -> int: the lines in DONE.\n- @property def ticket_count(self) -> int: every line.\n- hscaffold.model.module.board.view.phase.exception, file board_phase_block_exceptions.py: SEInvalidBoardPhaseBlockException first, then SEBoardPhaseBlockDuplicateTicket, SEBoardPhaseBlockInvalidRoadmapId, SEBoardPhaseBlockInvalidTickets, SEBoardPhaseBlockInvalidTitle.\n\n5. hscaffold.model.module.board.view.screen.screen: class BoardScreen(BaseModel), the whole board screen. It is also the --json document.\n- ADVICE_MAX: ClassVar[int] = 3\n- DATA_AGE_S_MIN: ClassVar[int] = 0\n- REQUIRED: ClassVar[Dict[str, str]] = {\"project\": \"project\"}\n- project: str\n- tool: Optional[str] = None: the configured project-management tool value, None when no tool.\n- source: BoardDataSource = BoardDataSource.FILES\n- data_age_s: Optional[int] = None: the age of the cached columns in whole seconds, at least DATA_AGE_S_MIN.\n- tool_unread: bool = False: True when --sync could not read the tool.\n- phases: List[BoardPhaseBlock] = []\n- warnings: List[str] = []: each stripped and non-empty.\n- advice: List[str] = []: each stripped and non-empty, at most ADVICE_MAX.\n- @model_validator(mode=\"after\") validate_phases raises SEBoardScreenDuplicatePhase when two phases share a roadmap_id.\n- def count(self, state: TicketState) -> int: the lines in that state across every phase.\n- hscaffold.model.module.board.view.screen.exception, file board_screen_exceptions.py: SEInvalidBoardScreenException first, then SEBoardScreenDuplicatePhase, SEBoardScreenInvalidAdvice, SEBoardScreenInvalidDataAge, SEBoardScreenInvalidPhases, SEBoardScreenInvalidProject, SEBoardScreenInvalidSource, SEBoardScreenInvalidTool, SEBoardScreenInvalidToolUnread, SEBoardScreenInvalidWarnings.\n\nmodel_dump(mode=\"json\", by_alias=True) gives kebab-case keys: roadmap-id, blocked-by, pull-request, checks-failed, data-age-s, tool-unread.",
    "done_when": "`uv run pytest tests/model/module/board/view -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/model/module/board/view` and `uv run mypy src/hscaffold` print no error.",
    "interface": "Package hscaffold.model.module.board.view. These are Pydantic v2 models, never dataclasses, and they import only hscaffold.model and hscaffold.core.exception.\n\nEvery model:\n- has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True);\n- gives every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> that raises the field's own exception;\n- turns None into the field's default, refuses a bool where an int is expected, strips strings and refuses empty ones.\n\nEvery exception subclasses its model's base exception, which subclasses SEInvalidModelException of hscaffold.core.exception.base_exceptions. It is raised with (cause: str, action: str), as SEBoardRegisterInvalidUrl(f\"Invalid url: {value!r}.\", \"Must be a non-empty string.\") is. Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.enums\n- @unique class BoardDataSource(StrEnum): CACHE = \"cache\", FILES = \"files\", LIVE = \"live\".\n- @unique class PullRequestCell(StrEnum): FOUND = \"found\", NONE = \"none\", PLAIN_GIT = \"plain-git\", UNKNOWN = \"unknown\".\n\n2. hscaffold.model.module.board.view.link.link: class BoardLink(BaseModel), the worktree and pull request of one ticket.\n- CHECKS_FAILED_MIN: ClassVar[int] = 0\n- PULL_REQUEST_MIN: ClassVar[int] = 1\n- worktree: Optional[str] = None: the worktree folder, relative to the project root, written with /.\n- branch: Optional[str] = None\n- pull_request: Optional[int] = None: the number, at least PULL_REQUEST_MIN.\n- cell: PullRequestCell = PullRequestCell.NONE: a member or its exact value.\n- checks_failed: int = 0: at least CHECKS_FAILED_MIN.\n- @model_validator(mode=\"after\") validate_cell raises SEBoardLinkCellMismatch when FOUND has no pull_request, when another cell has a pull_request, or when PLAIN_GIT has no branch.\n- hscaffold.model.module.board.view.link.exception, file board_link_exceptions.py: SEInvalidBoardLinkException first, then SEBoardLinkCellMismatch, SEBoardLinkInvalidBranch, SEBoardLinkInvalidCell, SEBoardLinkInvalidChecksFailed, SEBoardLinkInvalidPullRequest, SEBoardLinkInvalidWorktree.\n\n3. hscaffold.model.module.board.view.ticket.ticket: class BoardTicketLine(BaseModel), one ticket of the screen.\n- TICKET_ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n- REQUIRED: ClassVar[Dict[str, str]] = {\"roadmap_id\": \"roadmap-id\", \"title\": \"title\", \"state\": \"state\"}. A @model_validator(mode=\"before\") validate_required sets a missing required field to None, so that its own validator refuses it.\n- roadmap_id: str: matches TICKET_ID_PATTERN.\n- title: str\n- state: TicketState, from hscaffold.model.extension.adapter.pm.enums: a member or its exact value.\n- assignee: Optional[str] = None\n- blocked_by: List[str] = []: ticket ids, each matching TICKET_ID_PATTERN.\n- link: BoardLink = BoardLink(): a BoardLink or its mapping.\n- hscaffold.model.module.board.view.ticket.exception, file board_ticket_line_exceptions.py: SEInvalidBoardTicketLineException first, then SEBoardTicketLineInvalidAssignee, SEBoardTicketLineInvalidBlockedBy, SEBoardTicketLineInvalidLink, SEBoardTicketLineInvalidRoadmapId, SEBoardTicketLineInvalidState, SEBoardTicketLineInvalidTitle.\n\n4. hscaffold.model.module.board.view.phase.phase: class BoardPhaseBlock(BaseModel), one phase block.\n- PHASE_ID_PATTERN: ClassVar[str] = r\"^P\\d+$\"\n- REQUIRED: ClassVar[Dict[str, str]] = {\"roadmap_id\": \"roadmap-id\", \"title\": \"title\"}\n- COLUMN_ORDER: ClassVar[List[TicketState]] = [TicketState.DONE, TicketState.RUNNING, TicketState.IN_REVIEW, TicketState.PLANNED, TicketState.READY, TicketState.BACKLOG]\n- roadmap_id: str: matches PHASE_ID_PATTERN.\n- title: str\n- tickets: List[BoardTicketLine] = []: lines or their mappings.\n- @model_validator(mode=\"after\") validate_tickets raises SEBoardPhaseBlockDuplicateTicket when two lines share a roadmap_id.\n- def in_state(self, state: TicketState) -> List[BoardTicketLine]: the lines in that state, in their order.\n- def columns(self) -> List[TicketState]: COLUMN_ORDER, keeping only the states that hold a line.\n- @property def done_count(self) -> int: the lines in DONE.\n- @property def ticket_count(self) -> int: every line.\n- hscaffold.model.module.board.view.phase.exception, file board_phase_block_exceptions.py: SEInvalidBoardPhaseBlockException first, then SEBoardPhaseBlockDuplicateTicket, SEBoardPhaseBlockInvalidRoadmapId, SEBoardPhaseBlockInvalidTickets, SEBoardPhaseBlockInvalidTitle.\n\n5. hscaffold.model.module.board.view.screen.screen: class BoardScreen(BaseModel), the whole board screen. It is also the --json document.\n- ADVICE_MAX: ClassVar[int] = 3\n- DATA_AGE_S_MIN: ClassVar[int] = 0\n- REQUIRED: ClassVar[Dict[str, str]] = {\"project\": \"project\"}\n- project: str\n- tool: Optional[str] = None: the configured project-management tool value, None when no tool.\n- source: BoardDataSource = BoardDataSource.FILES\n- data_age_s: Optional[int] = None: the age of the cached columns in whole seconds, at least DATA_AGE_S_MIN.\n- tool_unread: bool = False: True when --sync could not read the tool.\n- phases: List[BoardPhaseBlock] = []\n- warnings: List[str] = []: each stripped and non-empty.\n- advice: List[str] = []: each stripped and non-empty, at most ADVICE_MAX.\n- @model_validator(mode=\"after\") validate_phases raises SEBoardScreenDuplicatePhase when two phases share a roadmap_id.\n- def count(self, state: TicketState) -> int: the lines in that state across every phase.\n- hscaffold.model.module.board.view.screen.exception, file board_screen_exceptions.py: SEInvalidBoardScreenException first, then SEBoardScreenDuplicatePhase, SEBoardScreenInvalidAdvice, SEBoardScreenInvalidDataAge, SEBoardScreenInvalidPhases, SEBoardScreenInvalidProject, SEBoardScreenInvalidSource, SEBoardScreenInvalidTool, SEBoardScreenInvalidToolUnread, SEBoardScreenInvalidWarnings.\n\nmodel_dump(mode=\"json\", by_alias=True) gives kebab-case keys: roadmap-id, blocked-by, pull-request, checks-failed, data-age-s, tool-unread.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "The --sync refresh of the board cache",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/board/view/sync/__init__.py",
      "src/hscaffold/module/board/view/sync/sync.py"
    ],
    "brief": "Write `BoardSync`, exactly as `interface` pins it and as K05's tests in `tests/module/board/view/sync/` check it. It reads the cards with `list_items` and rewrites the untracked board cache in the Git folder through `BoardCacheFile`, the only write `hscaffold board --sync` makes (BR-F6-02). A tool that cannot be read gives `None` and changes nothing (UC-F6-03, 3a).\n\nRules:\n- Do not create `src/hscaffold/module/board/view/__init__.py`, which K12 owns.\n- Follow AGENT.md: banners, Google docstrings, the logger stored by the class, lazy logs, WARNING on each degraded result, no credential logged.\n\nThe pages are:\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md\n- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md\n- The project-management tool interface: docs/technical/interfaces/pm-tool.md\n\nChange no test (TKT-19).\n\nInterface (the tests and the code meet on it): Existing names it is built on:\n- hscaffold.extension.adapter.pm.tool.ProjectToolAdapter: ID; def list_items(self) -> List[BoardItem].\n- hscaffold.model.extension.adapter.pm.board.item.item.BoardItem: roadmap_id, kind, title, tool_id, column: Optional[TicketState], closed: bool.\n- hscaffold.model.extension.adapter.pm.exception.SEProjectToolError, the family base.\n- hscaffold.model.module.board.cache.cache.BoardCache: entries: List[CacheEntry], pending: List[PendingMove].\n- hscaffold.model.module.board.cache.entry.entry.CacheEntry: roadmap_id, column, closed.\n- hscaffold.module.board.move.cache.cache.BoardCacheFile(root): def path(self) -> Path; def read(self) -> BoardCache; def write(self, cache: BoardCache) -> None, which raises hscaffold.module.board.move.exception.SEBoardMoveCacheUnwritable.\n\nModule hscaffold.module.board.view.sync.sync: class BoardSync.\n\ndef __init__(self, adapter: ProjectToolAdapter, cache_file: BoardCacheFile, logger: Optional[Logger] = None) -> None\n\ndef sync(self, cache: BoardCache) -> Optional[BoardCache]\n- Calls adapter.list_items() once.\n- On SEProjectToolError it logs at WARNING with type(error).__name__ and returns None. Nothing is written then.\n- Otherwise it builds BoardCache(entries=[CacheEntry(roadmap_id=item.roadmap_id, column=item.column, closed=item.closed) ...], pending=cache.pending), keeping the first item of a roadmap id seen twice.\n- It writes the cache with cache_file.write. On SEBoardMoveCacheUnwritable it logs at WARNING and still returns the fresh cache.\n- It returns the fresh cache and raises nothing.\n- No credential or item content is logged.",
    "done_when": "`uv run pytest tests/module/board/view/sync -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view/sync` and `uv run mypy src/hscaffold` print no error.",
    "interface": "Existing names it is built on:\n- hscaffold.extension.adapter.pm.tool.ProjectToolAdapter: ID; def list_items(self) -> List[BoardItem].\n- hscaffold.model.extension.adapter.pm.board.item.item.BoardItem: roadmap_id, kind, title, tool_id, column: Optional[TicketState], closed: bool.\n- hscaffold.model.extension.adapter.pm.exception.SEProjectToolError, the family base.\n- hscaffold.model.module.board.cache.cache.BoardCache: entries: List[CacheEntry], pending: List[PendingMove].\n- hscaffold.model.module.board.cache.entry.entry.CacheEntry: roadmap_id, column, closed.\n- hscaffold.module.board.move.cache.cache.BoardCacheFile(root): def path(self) -> Path; def read(self) -> BoardCache; def write(self, cache: BoardCache) -> None, which raises hscaffold.module.board.move.exception.SEBoardMoveCacheUnwritable.\n\nModule hscaffold.module.board.view.sync.sync: class BoardSync.\n\ndef __init__(self, adapter: ProjectToolAdapter, cache_file: BoardCacheFile, logger: Optional[Logger] = None) -> None\n\ndef sync(self, cache: BoardCache) -> Optional[BoardCache]\n- Calls adapter.list_items() once.\n- On SEProjectToolError it logs at WARNING with type(error).__name__ and returns None. Nothing is written then.\n- Otherwise it builds BoardCache(entries=[CacheEntry(roadmap_id=item.roadmap_id, column=item.column, closed=item.closed) ...], pending=cache.pending), keeping the first item of a roadmap id seen twice.\n- It writes the cache with cache_file.write. On SEBoardMoveCacheUnwritable it logs at WARNING and still returns the fresh cache.\n- It returns the fresh cache and raises nothing.\n- No credential or item content is logged.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Board screen view of the terminal kit",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K10"
    ],
    "files": [
      "src/hscaffold/core/terminal/output/view/board/__init__.py",
      "src/hscaffold/core/terminal/output/view/board/board.py"
    ],
    "brief": "Write `BoardScreenView`, the terminal-kit view that prints a `BoardScreen` as the screen S-F6-01, exactly as `interface` pins it and as K02's tests in `tests/core/terminal/output/view/board/board/` check it.\n\nRules:\n- The column icons, names, words and markers live only here, in `core/terminal/` (REQ-T09-07, criterion 10).\n- Plain output holds no ESC byte, no CR, no box drawing and only ASCII (REQ-T09-03).\n- Narrow terminals follow REQ-T09-05.\n- Print only through `self.console` (its `header`, `line`, `write` and `renderer()`), never `print`.\n- Follow AGENT.md: one class, banners, sync before async, Google docstrings, the logger stored by the class, lazy logs and every multi-statement method logging.\n\nThe pages are:\n- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- REQ-T09-03: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md\n- REQ-T09-05: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md\n- REQ-T09-07: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md\n- D32: docs/specs/06-decisions/product/d32-colourised-terminal-with-icons.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n\nChange no test (TKT-19).\n\nInterface (the tests and the code meet on it): Models it prints. They live in hscaffold.model.module.board.view, are frozen, forbid extra keys and have kebab-case aliases:\n- .enums: BoardDataSource(StrEnum) CACHE=\"cache\", FILES=\"files\", LIVE=\"live\"; PullRequestCell(StrEnum) FOUND=\"found\", NONE=\"none\", PLAIN_GIT=\"plain-git\", UNKNOWN=\"unknown\".\n- .link.link.BoardLink: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=NONE, checks_failed: int=0. FOUND needs a pull_request, the other cells none, and PLAIN_GIT a branch.\n- .ticket.ticket.BoardTicketLine: roadmap_id: str (T<n>.<nn>), title: str, state: TicketState (hscaffold.model.extension.adapter.pm.enums), assignee: Optional[str]=None, blocked_by: List[str]=[], link: BoardLink=BoardLink().\n- .phase.phase.BoardPhaseBlock: roadmap_id: str (P<n>), title: str, tickets: List[BoardTicketLine]=[]. COLUMN_ORDER = [DONE, RUNNING, IN_REVIEW, PLANNED, READY, BACKLOG]. def in_state(self, state: TicketState) -> List[BoardTicketLine]; def columns(self) -> List[TicketState] (the non-empty states, in COLUMN_ORDER); @property done_count -> int; @property ticket_count -> int.\n- .screen.screen.BoardScreen: project: str, tool: Optional[str]=None, source: BoardDataSource=FILES, data_age_s: Optional[int]=None, tool_unread: bool=False, phases: List[BoardPhaseBlock]=[], warnings: List[str]=[], advice: List[str]=[] (at most ADVICE_MAX=3). def count(self, state: TicketState) -> int.\n\nModule hscaffold.core.terminal.output.view.board.board: class BoardScreenView(TerminalView[BoardScreen]). The base is hscaffold.core.terminal.output.view.view.TerminalView, whose __init__(console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) sets self.console and self.logger.\n\nClassVars:\n- COMMAND: ClassVar[str] = \"board\"\n- WIDE_COLS_MIN: ClassVar[int] = 80\n- TITLE_COLS_MAX: ClassVar[int] = 24\n- COLUMN_ICONS: ClassVar[Dict[TicketState, str]] = {BACKLOG: \"📥\", READY: \"🟢\", PLANNED: \"📋\", RUNNING: \"🔄\", IN_REVIEW: \"👀\", DONE: \"🏁\"}\n- COLUMN_NAMES: ClassVar[Dict[TicketState, str]] = {BACKLOG: \"Backlog\", READY: \"Ready\", PLANNED: \"Planned\", RUNNING: \"Running\", IN_REVIEW: \"In review\", DONE: \"Done\"}\n- COLUMN_WORDS: ClassVar[Dict[TicketState, str]] = {BACKLOG: \"backlog\", READY: \"ready\", PLANNED: \"planned\", RUNNING: \"running\", IN_REVIEW: \"review\", DONE: \"done\"}\n- COMPACT: ClassVar[FrozenSet[TicketState]] = frozenset({DONE, READY, BACKLOG})\n- EMPTY_LINE: ClassVar[str] = \"The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create.\"\n- NO_TOOL_LINE: ClassVar[str] = \"No project-management tool is configured. Columns are computed from the files.\"\n- TOOL_UNREAD_LINE: ClassVar[str] = \"{tool} could not be read. Showing the cache, {age} old.\"\n- TOOL_UNREAD_BARE_LINE: ClassVar[str] = \"{tool} could not be read. Showing the cache.\"\n- PLAIN_GIT_CELL: ClassVar[str] = \"PR none (plain Git), branch {branch}\"\n- UNKNOWN_CELL: ClassVar[str] = \"PR unknown\"\n\nMethods:\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- def age_text(self, age_s: int) -> str: under 60 gives f\"{age_s} s\"; under 3600 gives f\"{age_s // 60} min\"; under 86400 gives f\"{age_s // 3600} h\"; otherwise days = age_s // 86400 gives \"1 day\" when days == 1, else f\"{days} days\".\n- def display(self, shown: BoardScreen) -> None: prints the whole screen through self.console and never through print. It raises nothing.\n\nWhat display prints, in order. plain = console.probe.is_plain(); width = console.probe.width(); narrow = width is not None and width < WIDE_COLS_MIN.\n\n1. The header, through console.header(COMMAND, title). Plain gives \"board: <title>\" then a rule of \"-\". Rich gives \"🗂️ board: <title>\" then a rule.\n   - title = f\"{project} roadmap on {tool or 'no tool'}, {freshness}, {count(RUNNING)} running, {count(IN_REVIEW)} in review\".\n   - freshness is \"live\" for LIVE, f\"synced {age_text(data_age_s)} ago\" for CACHE with an age, \"cached\" for CACHE without one, and \"from the files\" for FILES.\n2. When tool is None: console.line(LineKind.INFORMATION, NO_TOOL_LINE).\n3. When tool_unread: console.line(LineKind.WARNING, TOOL_UNREAD_LINE.format(tool=tool, age=age_text(data_age_s))), or TOOL_UNREAD_BARE_LINE.format(tool=tool) when data_age_s is None.\n4. Each warning: console.line(LineKind.WARNING, warning).\n5. When phases is empty: console.line(LineKind.INFORMATION, EMPTY_LINE). Otherwise, for each phase, one empty line, then the phase line f\"{roadmap_id} {title} [done {done_count}/{ticket_count}]\". Then, for each state of phase.columns():\n   - Plain: the column line f\"  {COLUMN_WORDS[s]} ({n})\", then one line per ticket, f\"    {COLUMN_WORDS[s]} {id} {title}{details}\".\n   - Rich, state in COMPACT: one line f\"  {COLUMN_ICONS[s]} {COLUMN_NAMES[s]} ({n})  \" + \"  \".join(items). An item is the ticket id, plus f\" waits for {' '.join(blocked_by)}\" when a BACKLOG ticket has blocked_by.\n   - Rich, other states: the line f\"  {COLUMN_ICONS[s]} {COLUMN_NAMES[s]} ({n})\", then one line per ticket, f\"    {id} {title}{details}\".\n6. Each advice line: one empty line before the first, then console.line(LineKind.NEXT_STEP, line) for each. That gives \"💡 next step ...\", or \"[next] next step ...\" in plain.\n\nThe details of a ticket line:\n- details = \"\" when there are no parts, else \", \" + \", \".join(parts).\n- The parts, in order: the assignee when set; the link parts; f\"waits for {' '.join(blocked_by)}\" for a BACKLOG ticket with blocked_by.\n- The link parts: FOUND gives [f\"PR #{pull_request}\"], plus f\"checks: {checks_failed} failed\" when checks_failed > 0. PLAIN_GIT gives [PLAIN_GIT_CELL.format(branch=branch)]. UNKNOWN gives [UNKNOWN_CELL], plus f\"worktree {worktree}\" when set. NONE gives [f\"worktree {worktree}\"] when set, else [].\n\nNarrow terminals:\n- A title wider than TITLE_COLS_MAX columns (console.cell_width) is cut to TITLE_COLS_MAX - 1 columns plus \"…\" in rich, and to TITLE_COLS_MAX - 3 plus \"...\" in plain.\n- The details move to a second line, f\"      {', '.join(parts)}\" (six spaces).\n- A plain pipe has width None, so it is never narrow.\n\nIndentation is kept. Plain lines go through console.write. Rich lines go through console.renderer().print(rich.text.Text(...), soft_wrap=True): the phase line in ThemeRole.ACCENT and each column lead styled by its state. No line is wider than 100 columns.",
    "done_when": "`uv run pytest tests/core/terminal -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/core/terminal/output/view/board` and `uv run mypy src/hscaffold` print no error.",
    "interface": "Models it prints. They live in hscaffold.model.module.board.view, are frozen, forbid extra keys and have kebab-case aliases:\n- .enums: BoardDataSource(StrEnum) CACHE=\"cache\", FILES=\"files\", LIVE=\"live\"; PullRequestCell(StrEnum) FOUND=\"found\", NONE=\"none\", PLAIN_GIT=\"plain-git\", UNKNOWN=\"unknown\".\n- .link.link.BoardLink: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=NONE, checks_failed: int=0. FOUND needs a pull_request, the other cells none, and PLAIN_GIT a branch.\n- .ticket.ticket.BoardTicketLine: roadmap_id: str (T<n>.<nn>), title: str, state: TicketState (hscaffold.model.extension.adapter.pm.enums), assignee: Optional[str]=None, blocked_by: List[str]=[], link: BoardLink=BoardLink().\n- .phase.phase.BoardPhaseBlock: roadmap_id: str (P<n>), title: str, tickets: List[BoardTicketLine]=[]. COLUMN_ORDER = [DONE, RUNNING, IN_REVIEW, PLANNED, READY, BACKLOG]. def in_state(self, state: TicketState) -> List[BoardTicketLine]; def columns(self) -> List[TicketState] (the non-empty states, in COLUMN_ORDER); @property done_count -> int; @property ticket_count -> int.\n- .screen.screen.BoardScreen: project: str, tool: Optional[str]=None, source: BoardDataSource=FILES, data_age_s: Optional[int]=None, tool_unread: bool=False, phases: List[BoardPhaseBlock]=[], warnings: List[str]=[], advice: List[str]=[] (at most ADVICE_MAX=3). def count(self, state: TicketState) -> int.\n\nModule hscaffold.core.terminal.output.view.board.board: class BoardScreenView(TerminalView[BoardScreen]). The base is hscaffold.core.terminal.output.view.view.TerminalView, whose __init__(console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) sets self.console and self.logger.\n\nClassVars:\n- COMMAND: ClassVar[str] = \"board\"\n- WIDE_COLS_MIN: ClassVar[int] = 80\n- TITLE_COLS_MAX: ClassVar[int] = 24\n- COLUMN_ICONS: ClassVar[Dict[TicketState, str]] = {BACKLOG: \"📥\", READY: \"🟢\", PLANNED: \"📋\", RUNNING: \"🔄\", IN_REVIEW: \"👀\", DONE: \"🏁\"}\n- COLUMN_NAMES: ClassVar[Dict[TicketState, str]] = {BACKLOG: \"Backlog\", READY: \"Ready\", PLANNED: \"Planned\", RUNNING: \"Running\", IN_REVIEW: \"In review\", DONE: \"Done\"}\n- COLUMN_WORDS: ClassVar[Dict[TicketState, str]] = {BACKLOG: \"backlog\", READY: \"ready\", PLANNED: \"planned\", RUNNING: \"running\", IN_REVIEW: \"review\", DONE: \"done\"}\n- COMPACT: ClassVar[FrozenSet[TicketState]] = frozenset({DONE, READY, BACKLOG})\n- EMPTY_LINE: ClassVar[str] = \"The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create.\"\n- NO_TOOL_LINE: ClassVar[str] = \"No project-management tool is configured. Columns are computed from the files.\"\n- TOOL_UNREAD_LINE: ClassVar[str] = \"{tool} could not be read. Showing the cache, {age} old.\"\n- TOOL_UNREAD_BARE_LINE: ClassVar[str] = \"{tool} could not be read. Showing the cache.\"\n- PLAIN_GIT_CELL: ClassVar[str] = \"PR none (plain Git), branch {branch}\"\n- UNKNOWN_CELL: ClassVar[str] = \"PR unknown\"\n\nMethods:\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- def age_text(self, age_s: int) -> str: under 60 gives f\"{age_s} s\"; under 3600 gives f\"{age_s // 60} min\"; under 86400 gives f\"{age_s // 3600} h\"; otherwise days = age_s // 86400 gives \"1 day\" when days == 1, else f\"{days} days\".\n- def display(self, shown: BoardScreen) -> None: prints the whole screen through self.console and never through print. It raises nothing.\n\nWhat display prints, in order. plain = console.probe.is_plain(); width = console.probe.width(); narrow = width is not None and width < WIDE_COLS_MIN.\n\n1. The header, through console.header(COMMAND, title). Plain gives \"board: <title>\" then a rule of \"-\". Rich gives \"🗂️ board: <title>\" then a rule.\n   - title = f\"{project} roadmap on {tool or 'no tool'}, {freshness}, {count(RUNNING)} running, {count(IN_REVIEW)} in review\".\n   - freshness is \"live\" for LIVE, f\"synced {age_text(data_age_s)} ago\" for CACHE with an age, \"cached\" for CACHE without one, and \"from the files\" for FILES.\n2. When tool is None: console.line(LineKind.INFORMATION, NO_TOOL_LINE).\n3. When tool_unread: console.line(LineKind.WARNING, TOOL_UNREAD_LINE.format(tool=tool, age=age_text(data_age_s))), or TOOL_UNREAD_BARE_LINE.format(tool=tool) when data_age_s is None.\n4. Each warning: console.line(LineKind.WARNING, warning).\n5. When phases is empty: console.line(LineKind.INFORMATION, EMPTY_LINE). Otherwise, for each phase, one empty line, then the phase line f\"{roadmap_id} {title} [done {done_count}/{ticket_count}]\". Then, for each state of phase.columns():\n   - Plain: the column line f\"  {COLUMN_WORDS[s]} ({n})\", then one line per ticket, f\"    {COLUMN_WORDS[s]} {id} {title}{details}\".\n   - Rich, state in COMPACT: one line f\"  {COLUMN_ICONS[s]} {COLUMN_NAMES[s]} ({n})  \" + \"  \".join(items). An item is the ticket id, plus f\" waits for {' '.join(blocked_by)}\" when a BACKLOG ticket has blocked_by.\n   - Rich, other states: the line f\"  {COLUMN_ICONS[s]} {COLUMN_NAMES[s]} ({n})\", then one line per ticket, f\"    {id} {title}{details}\".\n6. Each advice line: one empty line before the first, then console.line(LineKind.NEXT_STEP, line) for each. That gives \"💡 next step ...\", or \"[next] next step ...\" in plain.\n\nThe details of a ticket line:\n- details = \"\" when there are no parts, else \", \" + \", \".join(parts).\n- The parts, in order: the assignee when set; the link parts; f\"waits for {' '.join(blocked_by)}\" for a BACKLOG ticket with blocked_by.\n- The link parts: FOUND gives [f\"PR #{pull_request}\"], plus f\"checks: {checks_failed} failed\" when checks_failed > 0. PLAIN_GIT gives [PLAIN_GIT_CELL.format(branch=branch)]. UNKNOWN gives [UNKNOWN_CELL], plus f\"worktree {worktree}\" when set. NONE gives [f\"worktree {worktree}\"] when set, else [].\n\nNarrow terminals:\n- A title wider than TITLE_COLS_MAX columns (console.cell_width) is cut to TITLE_COLS_MAX - 1 columns plus \"…\" in rich, and to TITLE_COLS_MAX - 3 plus \"...\" in plain.\n- The details move to a second line, f\"      {', '.join(parts)}\" (six spaces).\n- A plain pipe has width None, so it is never narrow.\n\nIndentation is kept. Plain lines go through console.write. Rich lines go through console.renderer().print(rich.text.Text(...), soft_wrap=True): the phase line in ThemeRole.ACCENT and each column lead styled by its state. No line is wider than 100 columns.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Ticket states computed from the files",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/board/view/__init__.py",
      "src/hscaffold/module/board/view/state/__init__.py",
      "src/hscaffold/module/board/view/state/state.py",
      "src/hscaffold/module/board/view/state/done/__init__.py",
      "src/hscaffold/module/board/view/state/done/done.py",
      "src/hscaffold/module/board/view/state/record/__init__.py",
      "src/hscaffold/module/board/view/state/record/record.py"
    ],
    "brief": "Write `TicketStateReader`, exactly as `interface` pins it and as K03's tests in `tests/module/board/view/state/` check it. It gives each ticket the column the cache holds, or the one the files and the repository give when there is none, as BR-F6-06 says for a project with no tool.\n\nThis task also creates `src/hscaffold/module/board/view/__init__.py`, the package of the other view tasks, as an empty file.\n\nRules:\n- Only read: nothing is written (BR-F6-02).\n- Follow AGENT.md: banners, sync before async, Google docstrings, the logger stored by the class, lazy logs and every multi-statement method logging.\n- Import the start-rule readers; never change them, as `src/hscaffold/module/ticket/start/rule/` is held by T6.10.\n\nThe pages are:\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n- REQ-T04-06: docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md\n- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md\n\nChange no test (TKT-19).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.board.view.state.state: class TicketStateReader.\n\nIt is built on these existing names:\n- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind: BoardItemKind, title, parent, blocked_by: List[str], milestone.\n- hscaffold.model.extension.adapter.pm.enums: BoardItemKind.TICKET; TicketState BACKLOG, READY, PLANNED, RUNNING, IN_REVIEW, DONE.\n- hscaffold.model.module.board.cache.cache.BoardCache: def state_of(self, roadmap_id: str) -> Optional[TicketState].\n- hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch): def finished(self) -> Set[str]; async def merged(self) -> Set[str].\n- hscaffold.module.ticket.start.rule.record.record.TicketRunRecord(root): async def started(self, ticket_id: str) -> bool; async def complete(self, ticket_id: str) -> bool.\n- hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder): def exists(self) -> bool.\n- hscaffold.model.core.config.harness.config.config.HarnessConfig: config.git.development_branch.\n\nTICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n\ndef __init__(self, root: Path, config: HarnessConfig, done: Optional[DoneTickets] = None, record: Optional[TicketRunRecord] = None, logger: Optional[Logger] = None) -> None\n- done defaults to DoneTickets(root, config.git.development_branch).\n- record defaults to TicketRunRecord(root).\n\nasync def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> Dict[str, TicketState]\n- Returns one entry per record of kind BoardItemKind.TICKET, keyed by roadmap_id. Phase and epic records are left out.\n- For each ticket: when cache.state_of(id) is not None, that state. Otherwise the first rule that holds:\n  1. id in await done.merged() gives DONE.\n  2. id in done.finished(), or await record.complete(id), gives IN_REVIEW.\n  3. await record.started(id) gives RUNNING.\n  4. TicketPlanFile(root / TICKETS_FOLDER / id).exists() gives PLANNED.\n  5. Every id of blocked_by in merged | finished gives READY.\n  6. Otherwise BACKLOG.\n- merged and finished are read once per call.\n- Nothing is written, and nothing is raised for a ticket with no folder.\n- The caller passes an empty BoardCache() when no project-management tool is configured.",
    "done_when": "`uv run pytest tests/module/board/view/state -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view` and `uv run mypy src/hscaffold` print no error.",
    "interface": "Module hscaffold.module.board.view.state.state: class TicketStateReader.\n\nIt is built on these existing names:\n- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind: BoardItemKind, title, parent, blocked_by: List[str], milestone.\n- hscaffold.model.extension.adapter.pm.enums: BoardItemKind.TICKET; TicketState BACKLOG, READY, PLANNED, RUNNING, IN_REVIEW, DONE.\n- hscaffold.model.module.board.cache.cache.BoardCache: def state_of(self, roadmap_id: str) -> Optional[TicketState].\n- hscaffold.module.ticket.start.rule.done.done.DoneTickets(root, development_branch): def finished(self) -> Set[str]; async def merged(self) -> Set[str].\n- hscaffold.module.ticket.start.rule.record.record.TicketRunRecord(root): async def started(self, ticket_id: str) -> bool; async def complete(self, ticket_id: str) -> bool.\n- hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder): def exists(self) -> bool.\n- hscaffold.model.core.config.harness.config.config.HarnessConfig: config.git.development_branch.\n\nTICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n\ndef __init__(self, root: Path, config: HarnessConfig, done: Optional[DoneTickets] = None, record: Optional[TicketRunRecord] = None, logger: Optional[Logger] = None) -> None\n- done defaults to DoneTickets(root, config.git.development_branch).\n- record defaults to TicketRunRecord(root).\n\nasync def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> Dict[str, TicketState]\n- Returns one entry per record of kind BoardItemKind.TICKET, keyed by roadmap_id. Phase and epic records are left out.\n- For each ticket: when cache.state_of(id) is not None, that state. Otherwise the first rule that holds:\n  1. id in await done.merged() gives DONE.\n  2. id in done.finished(), or await record.complete(id), gives IN_REVIEW.\n  3. await record.started(id) gives RUNNING.\n  4. TicketPlanFile(root / TICKETS_FOLDER / id).exists() gives PLANNED.\n  5. Every id of blocked_by in merged | finished gives READY.\n  6. Otherwise BACKLOG.\n- merged and finished are read once per call.\n- Nothing is written, and nothing is raised for a ticket with no folder.\n- The caller passes an empty BoardCache() when no project-management tool is configured.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "Worktree and pull request links of the tickets",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/board/view/link/__init__.py",
      "src/hscaffold/module/board/view/link/link.py"
    ],
    "brief": "Write `TicketLinkReader`, exactly as `interface` pins it and as K04's tests in `tests/module/board/view/link/` check it. It reads each ticket's branch and worktree through `GitProcess`, and its pull request and failed checks through the Git host adapter.\n\nAn unreachable host makes the cells unknown with one warning naming the adapter (UC-F6-03, 4a). Plain Git shows that there is no pull request, and the branch (A5).\n\nRules:\n- Only read.\n- No credential or host answer is logged: use `type(error).__name__`.\n- Do not create `src/hscaffold/module/board/view/__init__.py`, which K12 owns.\n- Follow AGENT.md: banners, sync before async, Google docstrings, the logger stored by the class, lazy logs, WARNING on a degraded result, and every multi-statement method logging.\n\nThe pages are:\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- The Git host interface: docs/technical/interfaces/git-host.md\n- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md\n- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md\n\nChange no test (TKT-19).\n\nInterface (the tests and the code meet on it): Model it returns: hscaffold.model.module.board.view.link.link.BoardLink, frozen, kebab-case aliases.\n- Fields: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=PullRequestCell.NONE, checks_failed: int=0.\n- FOUND needs a pull_request, the other cells none, and PLAIN_GIT a branch.\n- hscaffold.model.module.board.view.enums.PullRequestCell(StrEnum): FOUND=\"found\", NONE=\"none\", PLAIN_GIT=\"plain-git\", UNKNOWN=\"unknown\".\n\nExisting names it is built on:\n- hscaffold.extension.adapter.git.host.GitHostAdapter: ID; def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]; def check_status(self, ref: str) -> Union[List[CheckRun], Degradation].\n- hscaffold.model.extension.adapter.git.pull.request.request.PullRequest: number, address, head, base, state.\n- hscaffold.model.extension.adapter.git.run.check.run.CheckRun: name, state: CheckState.\n- hscaffold.model.extension.adapter.git.enums.CheckState.FAILURE.\n- The family hscaffold.model.extension.adapter.git.exception.SEGitHostError and its SEGitHostUnreachableError.\n- hscaffold.core.git.process.process.GitProcess: await call(args: List[str], folder: Path) -> str, raising hscaffold.core.git.exception.SEGitError.\n- hscaffold.module.board.branch.ticket.ticket.BranchTicket: def of_branch(self, name: str) -> Optional[str].\n\nModule hscaffold.module.board.view.link.link: class TicketLinkReader.\n\nUNREACHABLE_LINE: ClassVar[str] = \"The Git host {adapter} could not be read: the pull request cells are unknown.\"\n\ndef __init__(self, root: Path, host: Optional[GitHostAdapter], plain_git: bool, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n\nasync def links(self, tickets: Sequence[str]) -> Tuple[Dict[str, BoardLink], List[str]]\n- Returns one BoardLink per ticket id given, and the warnings.\n- It reads the worktrees with git worktree list --porcelain and the local branches with git for-each-ref --format=%(refname:short) refs/heads/, through GitProcess in root.\n- A ticket's branch is the first branch whose BranchTicket().of_branch(name) is the ticket, preferring a branch that has a worktree.\n- The worktree is os.path.relpath(worktree, root) written with /. The main checkout is never a ticket's worktree.\n- A ticket with no branch gets BoardLink(), with cell NONE.\n- With plain_git, a ticket with a branch gets cell PLAIN_GIT and its branch, and the host is never called.\n- With host None and not plain_git, the cell is NONE, with branch and worktree.\n- Otherwise host.find_pull_request(branch):\n  - A PullRequest gives cell FOUND with pull_request=number, and checks_failed = the CheckRuns of host.check_status(pr.head) in CheckState.FAILURE, or 0 when that is a Degradation.\n  - None gives NONE.\n  - A Degradation gives UNKNOWN.\n  - Any SEGitHostError gives UNKNOWN for that ticket and every later one, with no further host call, and one warning UNREACHABLE_LINE.format(adapter=host.ID), logged at WARNING.\n- An SEGitError, for no repository, gives no branches and no worktrees, logged at WARNING. links() raises nothing.\n- Nothing is written.",
    "done_when": "`uv run pytest tests/module/board/view/link -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view/link` and `uv run mypy src/hscaffold` print no error.",
    "interface": "Model it returns: hscaffold.model.module.board.view.link.link.BoardLink, frozen, kebab-case aliases.\n- Fields: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=PullRequestCell.NONE, checks_failed: int=0.\n- FOUND needs a pull_request, the other cells none, and PLAIN_GIT a branch.\n- hscaffold.model.module.board.view.enums.PullRequestCell(StrEnum): FOUND=\"found\", NONE=\"none\", PLAIN_GIT=\"plain-git\", UNKNOWN=\"unknown\".\n\nExisting names it is built on:\n- hscaffold.extension.adapter.git.host.GitHostAdapter: ID; def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]; def check_status(self, ref: str) -> Union[List[CheckRun], Degradation].\n- hscaffold.model.extension.adapter.git.pull.request.request.PullRequest: number, address, head, base, state.\n- hscaffold.model.extension.adapter.git.run.check.run.CheckRun: name, state: CheckState.\n- hscaffold.model.extension.adapter.git.enums.CheckState.FAILURE.\n- The family hscaffold.model.extension.adapter.git.exception.SEGitHostError and its SEGitHostUnreachableError.\n- hscaffold.core.git.process.process.GitProcess: await call(args: List[str], folder: Path) -> str, raising hscaffold.core.git.exception.SEGitError.\n- hscaffold.module.board.branch.ticket.ticket.BranchTicket: def of_branch(self, name: str) -> Optional[str].\n\nModule hscaffold.module.board.view.link.link: class TicketLinkReader.\n\nUNREACHABLE_LINE: ClassVar[str] = \"The Git host {adapter} could not be read: the pull request cells are unknown.\"\n\ndef __init__(self, root: Path, host: Optional[GitHostAdapter], plain_git: bool, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n\nasync def links(self, tickets: Sequence[str]) -> Tuple[Dict[str, BoardLink], List[str]]\n- Returns one BoardLink per ticket id given, and the warnings.\n- It reads the worktrees with git worktree list --porcelain and the local branches with git for-each-ref --format=%(refname:short) refs/heads/, through GitProcess in root.\n- A ticket's branch is the first branch whose BranchTicket().of_branch(name) is the ticket, preferring a branch that has a worktree.\n- The worktree is os.path.relpath(worktree, root) written with /. The main checkout is never a ticket's worktree.\n- A ticket with no branch gets BoardLink(), with cell NONE.\n- With plain_git, a ticket with a branch gets cell PLAIN_GIT and its branch, and the host is never called.\n- With host None and not plain_git, the cell is NONE, with branch and worktree.\n- Otherwise host.find_pull_request(branch):\n  - A PullRequest gives cell FOUND with pull_request=number, and checks_failed = the CheckRuns of host.check_status(pr.head) in CheckState.FAILURE, or 0 when that is a Degradation.\n  - None gives NONE.\n  - A Degradation gives UNKNOWN.\n  - Any SEGitHostError gives UNKNOWN for that ticket and every later one, with no further host call, and one warning UNREACHABLE_LINE.format(adapter=host.ID), logged at WARNING.\n- An SEGitError, for no repository, gives no branches and no worktrees, logged at WARNING. links() raises nothing.\n- Nothing is written.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Advice lines of the board",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/board/view/advice/__init__.py",
      "src/hscaffold/module/board/view/advice/advice.py",
      "src/hscaffold/module/board/view/advice/limit/__init__.py",
      "src/hscaffold/module/board/view/advice/limit/limit.py"
    ],
    "brief": "Write `BoardAdvice`, exactly as `interface` pins it and as K06's tests in `tests/module/board/view/advice/` check it. It gives at most three lines:\n- the Ready tickets the start rule accepts now (BR-F5-08);\n- the In review tickets whose checks failed, each with its pull request;\n- the count of merged tickets whose worktree is still there.\n\nRules:\n- Import `StartRule` and never change it: `src/hscaffold/module/ticket/start/rule/rule.py` is held by T6.10.\n- Do not create `src/hscaffold/module/board/view/__init__.py`, which K12 owns.\n- Follow AGENT.md: banners, sync before async, Google docstrings, the logger stored by the class, lazy logs and every multi-statement method logging.\n\nThe pages are:\n- UC-F6-03, flow 6: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- BR-F5-08: docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n\nChange no test (TKT-19).\n\nInterface (the tests and the code meet on it): Models it reads, from hscaffold.model.module.board.view:\n- .phase.phase.BoardPhaseBlock: roadmap_id, title, tickets: List[BoardTicketLine]; def in_state(self, state: TicketState) -> List[BoardTicketLine].\n- .ticket.ticket.BoardTicketLine: roadmap_id, title, state: TicketState, assignee, blocked_by, link: BoardLink.\n- .link.link.BoardLink: worktree: Optional[str], branch, pull_request: Optional[int], cell: PullRequestCell, checks_failed: int.\n- .enums.PullRequestCell: FOUND=\"found\", NONE, PLAIN_GIT, UNKNOWN.\n\nExisting names it is built on:\n- hscaffold.module.ticket.start.rule.rule.StartRule(root, config): PLAN_REASON: ClassVar[str] = \"The plan of {ticket} is not approved.\"; async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict.\n- hscaffold.model.module.ticket.start.verdict.verdict.StartVerdict: ticket, state: StartState, reasons: List[str].\n- hscaffold.model.module.ticket.start.enums.StartState.READY.\n- hscaffold.model.module.ticket.row.row.RoadmapTicketRow.\n- hscaffold.model.core.config.harness.config.config.HarnessConfig.\n\nModule hscaffold.module.board.view.advice.advice: class BoardAdvice.\n\nClassVars:\n- READY_LINE: ClassVar[str] = \"Ready now: {tickets} (the start rule accepts {pronoun}). Plan with: hscaffold ticket plan {first}\"\n- REVIEW_LINE: ClassVar[str] = \"In review, checks failed: {tickets}\"\n- MERGED_LINE: ClassVar[str] = \"Merged, worktree still there: {count}. Free them with: hscaffold board prune\"\n- LINES_MAX: ClassVar[int] = 3\n\ndef __init__(self, root: Path, config: HarnessConfig, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None\n- rule defaults to StartRule(root, config).\n\nasync def lines(self, phases: Sequence[BoardPhaseBlock], rows: Mapping[str, RoadmapTicketRow]) -> List[str]\n- Ready: for each READY ticket of the phases, in order, that has a row: verdict = await rule.judge(row, [], set()).\n  - The ticket is accepted when verdict.state is StartState.READY, or when verdict.reasons == [StartRule.PLAN_REASON.format(ticket=id)].\n  - The line is READY_LINE with tickets = \", \".join(accepted ids), pronoun = \"it\" for one and \"them\" for several, and first = the first accepted id.\n- Review: the IN_REVIEW tickets whose link.cell is FOUND and link.checks_failed > 0. The line is REVIEW_LINE with tickets = \"; \".join(f\"{id}, PR #{link.pull_request}\").\n- Merged: the DONE tickets whose link.worktree is not None. The line is MERGED_LINE with count = their number.\n- Returns the lines that apply, in the order ready, review, merged, at most LINES_MAX, and raises nothing.",
    "done_when": "`uv run pytest tests/module/board/view/advice -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view/advice` and `uv run mypy src/hscaffold` print no error.",
    "interface": "Models it reads, from hscaffold.model.module.board.view:\n- .phase.phase.BoardPhaseBlock: roadmap_id, title, tickets: List[BoardTicketLine]; def in_state(self, state: TicketState) -> List[BoardTicketLine].\n- .ticket.ticket.BoardTicketLine: roadmap_id, title, state: TicketState, assignee, blocked_by, link: BoardLink.\n- .link.link.BoardLink: worktree: Optional[str], branch, pull_request: Optional[int], cell: PullRequestCell, checks_failed: int.\n- .enums.PullRequestCell: FOUND=\"found\", NONE, PLAIN_GIT, UNKNOWN.\n\nExisting names it is built on:\n- hscaffold.module.ticket.start.rule.rule.StartRule(root, config): PLAN_REASON: ClassVar[str] = \"The plan of {ticket} is not approved.\"; async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict.\n- hscaffold.model.module.ticket.start.verdict.verdict.StartVerdict: ticket, state: StartState, reasons: List[str].\n- hscaffold.model.module.ticket.start.enums.StartState.READY.\n- hscaffold.model.module.ticket.row.row.RoadmapTicketRow.\n- hscaffold.model.core.config.harness.config.config.HarnessConfig.\n\nModule hscaffold.module.board.view.advice.advice: class BoardAdvice.\n\nClassVars:\n- READY_LINE: ClassVar[str] = \"Ready now: {tickets} (the start rule accepts {pronoun}). Plan with: hscaffold ticket plan {first}\"\n- REVIEW_LINE: ClassVar[str] = \"In review, checks failed: {tickets}\"\n- MERGED_LINE: ClassVar[str] = \"Merged, worktree still there: {count}. Free them with: hscaffold board prune\"\n- LINES_MAX: ClassVar[int] = 3\n\ndef __init__(self, root: Path, config: HarnessConfig, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None\n- rule defaults to StartRule(root, config).\n\nasync def lines(self, phases: Sequence[BoardPhaseBlock], rows: Mapping[str, RoadmapTicketRow]) -> List[str]\n- Ready: for each READY ticket of the phases, in order, that has a row: verdict = await rule.judge(row, [], set()).\n  - The ticket is accepted when verdict.state is StartState.READY, or when verdict.reasons == [StartRule.PLAN_REASON.format(ticket=id)].\n  - The line is READY_LINE with tickets = \", \".join(accepted ids), pronoun = \"it\" for one and \"them\" for several, and first = the first accepted id.\n- Review: the IN_REVIEW tickets whose link.cell is FOUND and link.checks_failed > 0. The line is REVIEW_LINE with tickets = \"; \".join(f\"{id}, PR #{link.pull_request}\").\n- Merged: the DONE tickets whose link.worktree is not None. The line is MERGED_LINE with count = their number.\n- Returns the lines that apply, in the order ready, review, merged, at most LINES_MAX, and raises nothing.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Builder of the phase blocks",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/board/view/screen/__init__.py",
      "src/hscaffold/module/board/view/screen/screen.py"
    ],
    "brief": "Write `BoardScreenBuilder`, exactly as `interface` pins it and as K07's tests in `tests/module/board/view/screen/` check it. It builds one block per phase from the roadmap's board records (BR-F6-05). Each ticket gets its state, its link, its live claim's person as assignee and its prerequisites that are not done, and the builder applies `--phase`.\n\nRules:\n- Do not create `src/hscaffold/module/board/view/__init__.py`, which K12 owns.\n- Follow AGENT.md: banners, Google docstrings, the logger stored by the class, lazy logs and every multi-statement method logging.\n\nThe pages are:\n- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md\n- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md\n\nChange no test (TKT-19).\n\nInterface (the tests and the code meet on it): Models it builds, from hscaffold.model.module.board.view. All are frozen, forbid extra keys and have kebab-case aliases:\n- .link.link.BoardLink: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=PullRequestCell.NONE, checks_failed: int=0.\n- .ticket.ticket.BoardTicketLine: roadmap_id: str, title: str, state: TicketState, assignee: Optional[str]=None, blocked_by: List[str]=[], link: BoardLink=BoardLink().\n- .phase.phase.BoardPhaseBlock: roadmap_id: str (P<n>), title: str, tickets: List[BoardTicketLine]=[].\n\nExisting names it is built on:\n- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind: BoardItemKind (PHASE, EPIC, TICKET), title, parent, blocked_by: List[str], milestone. BoardOutline gives a ticket the milestone f\"P{n}\".\n- hscaffold.model.module.board.claim.register.register.ClaimRegister: claims: List[ClaimRecord].\n- hscaffold.model.module.board.claim.record.record.ClaimRecord: ticket, person, release_reason: Optional[ClaimReleaseReason].\n- hscaffold.model.extension.adapter.pm.enums.TicketState.\n\nModule hscaffold.module.board.view.screen.screen: class BoardScreenBuilder.\n\ndef __init__(self, logger: Optional[Logger] = None) -> None\n\ndef phases(self, records: Sequence[BoardRecord], states: Mapping[str, TicketState], links: Mapping[str, BoardLink], claims: ClaimRegister, phase: Optional[str] = None) -> List[BoardPhaseBlock]\n- One block per PHASE record, in record order, with BoardPhaseBlock(roadmap_id=record.roadmap_id, title=record.title).\n- Its tickets are the TICKET records whose milestone is the phase id, in record order.\n- Each line is BoardTicketLine with:\n  - roadmap_id, title and state = states.get(id, TicketState.BACKLOG);\n  - assignee = the person of the first claim whose ticket is the id and whose release_reason is None, else None;\n  - blocked_by = the record's blocked_by whose state in states is not DONE;\n  - link = links.get(id, BoardLink()).\n- With phase set, only the block of that id is returned, or [] when no phase has it.\n- It raises nothing and writes nothing.",
    "done_when": "`uv run pytest tests/module/board/view/screen -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view/screen` and `uv run mypy src/hscaffold` print no error.",
    "interface": "Models it builds, from hscaffold.model.module.board.view. All are frozen, forbid extra keys and have kebab-case aliases:\n- .link.link.BoardLink: worktree: Optional[str]=None, branch: Optional[str]=None, pull_request: Optional[int]=None, cell: PullRequestCell=PullRequestCell.NONE, checks_failed: int=0.\n- .ticket.ticket.BoardTicketLine: roadmap_id: str, title: str, state: TicketState, assignee: Optional[str]=None, blocked_by: List[str]=[], link: BoardLink=BoardLink().\n- .phase.phase.BoardPhaseBlock: roadmap_id: str (P<n>), title: str, tickets: List[BoardTicketLine]=[].\n\nExisting names it is built on:\n- hscaffold.model.module.board.record.record.BoardRecord: roadmap_id, kind: BoardItemKind (PHASE, EPIC, TICKET), title, parent, blocked_by: List[str], milestone. BoardOutline gives a ticket the milestone f\"P{n}\".\n- hscaffold.model.module.board.claim.register.register.ClaimRegister: claims: List[ClaimRecord].\n- hscaffold.model.module.board.claim.record.record.ClaimRecord: ticket, person, release_reason: Optional[ClaimReleaseReason].\n- hscaffold.model.extension.adapter.pm.enums.TicketState.\n\nModule hscaffold.module.board.view.screen.screen: class BoardScreenBuilder.\n\ndef __init__(self, logger: Optional[Logger] = None) -> None\n\ndef phases(self, records: Sequence[BoardRecord], states: Mapping[str, TicketState], links: Mapping[str, BoardLink], claims: ClaimRegister, phase: Optional[str] = None) -> List[BoardPhaseBlock]\n- One block per PHASE record, in record order, with BoardPhaseBlock(roadmap_id=record.roadmap_id, title=record.title).\n- Its tickets are the TICKET records whose milestone is the phase id, in record order.\n- Each line is BoardTicketLine with:\n  - roadmap_id, title and state = states.get(id, TicketState.BACKLOG);\n  - assignee = the person of the first claim whose ticket is the id and whose release_reason is None, else None;\n  - blocked_by = the record's blocked_by whose state in states is not DONE;\n  - link = links.get(id, BoardLink()).\n- With phase set, only the block of that id is returned, or [] when no phase has it.\n- It raises nothing and writes nothing.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "The board flow behind hscaffold board",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K11",
      "K12",
      "K13",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/board/view/view.py"
    ],
    "brief": "Write `BoardView(BoardFlow)`, exactly as `interface` pins it and as K08's tests in `tests/module/board/view/view/` check it. It ties the pieces together:\n1. harness.yaml;\n2. the roadmap's records (empty gives the Empty state and exit 0; malformed gives the Error state and exit 1);\n3. the cache with its age;\n4. with `--sync` only, the `Syncing the board with <tool>...` line and `BoardSync` (a failure keeps the cache and warns with its age, still exit 0);\n5. the states, the links, the claims, the phase blocks with `--phase` (unknown gives exit 2) and the advice;\n6. the `BoardScreen`, printed by `BoardScreenView` or as JSON with `--json`.\n\n`entry` lets the command, which holds no logic, run it only when no subcommand is invoked.\n\nRules:\n- Without `--sync` the tool is never built or called (NFR-PERF-06).\n- No tracked file is ever written (BR-F6-02).\n- Build no runnable. Pass no logger when creating classes.\n- Follow AGENT.md: banners, sync methods before async, Google docstrings, ERROR just before any raise, WARNING on each degraded path, lazy logs.\n\nThe pages are:\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md\n- BR-F6-05: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n- REQ-T04-06: docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md\n- REQ-T09-03: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md\n- The performance budget: docs/specs/05-non-functional/performance.md\n- The Git host interface: docs/technical/interfaces/git-host.md\n- The project-management tool interface: docs/technical/interfaces/pm-tool.md\n\nChange no test (TKT-19).\n\nInterface (the tests and the code meet on it): Models, in hscaffold.model.module.board.view:\n- .enums: BoardDataSource CACHE=\"cache\", FILES=\"files\", LIVE=\"live\"; PullRequestCell FOUND=\"found\", NONE=\"none\", PLAIN_GIT=\"plain-git\", UNKNOWN=\"unknown\".\n- .screen.screen.BoardScreen: project: str, tool: Optional[str]=None, source: BoardDataSource=FILES, data_age_s: Optional[int]=None, tool_unread: bool=False, phases: List[BoardPhaseBlock]=[], warnings: List[str]=[], advice: List[str]=[] (at most 3).\n- .phase.phase.BoardPhaseBlock, .ticket.ticket.BoardTicketLine and .link.link.BoardLink: as named in the classes below.\n\nCollaborators it uses, each in its own module:\n- hscaffold.module.board.view.state.state.TicketStateReader(root, config): async states(records, cache) -> Dict[str, TicketState].\n- hscaffold.module.board.view.link.link.TicketLinkReader(root, host: Optional[GitHostAdapter], plain_git: bool): async links(tickets) -> Tuple[Dict[str, BoardLink], List[str]]. Its warning is \"The Git host {adapter} could not be read: the pull request cells are unknown.\"\n- hscaffold.module.board.view.sync.sync.BoardSync(adapter, cache_file): sync(cache) -> Optional[BoardCache], None when the tool cannot be read.\n- hscaffold.module.board.view.advice.advice.BoardAdvice(root, config, rule): async lines(phases, rows) -> List[str].\n- hscaffold.module.board.view.screen.screen.BoardScreenBuilder(): phases(records, states, links, claims, phase) -> List[BoardPhaseBlock].\n- hscaffold.core.terminal.output.view.board.board.BoardScreenView(console): display(screen). Its lines: NO_TOOL_LINE \"No project-management tool is configured. Columns are computed from the files.\", EMPTY_LINE \"The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create.\", TOOL_UNREAD_LINE \"{tool} could not be read. Showing the cache, {age} old.\", age \"2 days\" for 172800 s, PLAIN_GIT_CELL \"PR none (plain Git), branch {branch}\" and UNKNOWN_CELL \"PR unknown\".\n- Existing: hscaffold.module.board.flow.BoardFlow(root, console) with harness() -> HarnessConfig, which raises SEBoardConfigRefused or SEBoardModuleOff; hscaffold.module.board.board.outline.outline.BoardOutline(root) with records() -> List[BoardRecord], which raises SEBoardCreationRoadmapMissing or SEBoardCreationRoadmapMalformed (hscaffold.module.board.board.exception), and with .roadmap.rows() -> List[RoadmapTicketRow]; hscaffold.module.board.move.cache.cache.BoardCacheFile(root); hscaffold.module.board.claim.file.file.ClaimFile(root).read() -> ClaimRegister; hscaffold.module.board.column.column.BoardColumn().mapping(config); hscaffold.extension.adapter.lookup.lookup.AdapterLookup with project_tool(config, mapping) and git_host(config), which raise SERegistryError; hscaffold.core.exception.enums.ExitCode SUCCESS=0, FAILURE=1, USAGE=2; hscaffold.model.core.config.pm.enums.ProjectManagementTool.NONE; hscaffold.model.core.config.git.enums.GitHost.PLAIN.\n\nModule hscaffold.module.board.view.view: class BoardView(BoardFlow).\n\nClassVars:\n- SYNC_LINE: ClassVar[str] = \"Syncing the board with {tool}...\"\n- ERROR_LINE: ClassVar[str] = \"The board cannot be read: no cache, no tool and no roadmap.\"\n- PHASE_LINE: ClassVar[str] = \"No phase {phase} in the roadmap.\"\n\ndef __init__(self, root: Path, plain: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, host: Optional[GitHostAdapter] = None, cache_file: Optional[BoardCacheFile] = None, outline: Optional[BoardOutline] = None, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None\n- console defaults to TerminalConsole(ModeProbe(plain=plain)).\n- adapter and host default to None: built from harness.yaml only when needed.\n- cache_file defaults to BoardCacheFile(root), outline to BoardOutline(root), and rule to None (BoardAdvice's default).\n\ndef entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None\n- When subcommand is not None, it logs at DEBUG and returns without calling leave.\n- Otherwise it calls leave(int(asyncio.run(self.show(sync, phase, as_json)))).\n\nasync def show(self, sync: bool = False, phase: Optional[str] = None, as_json: bool = False) -> ExitCode\n1. config = self.harness(). Its exceptions propagate, as in the other board commands.\n2. records = self.outline.records().\n   - SEBoardCreationRoadmapMissing: display BoardScreen(project=config.project.name, tool=...) with no phases, which prints the empty line, and return SUCCESS.\n   - SEBoardCreationRoadmapMalformed: console.line(LineKind.FAILED, ERROR_LINE), then console.line(LineKind.INFORMATION, error.cause), and return FAILURE.\n3. Tool:\n   - When config.project_management.tool is ProjectManagementTool.NONE: tool=None, cache=BoardCache(), source FILES, and the cache file is never read.\n   - Otherwise: tool = config.project_management.tool.value, cache = cache_file.read(), source CACHE when it has entries, else FILES. data_age_s = the whole seconds between now (UTC) and the cache file's mtime, None when the file is missing.\n   - With sync: console.line(LineKind.RUNNING, SYNC_LINE.format(tool=tool)); adapter = self.adapter or AdapterLookup().project_tool(config, BoardColumn().mapping(config)). An SERegistryError gives tool_unread=True and its cause as a warning. fresh = BoardSync(adapter, cache_file).sync(cache): None gives tool_unread=True and the cache kept; otherwise cache=fresh, source LIVE and data_age_s None.\n   - Without sync, the tool is never built or called.\n4. states = await TicketStateReader(root, config).states(records, cache).\n5. Host: plain_git = config.git.host is GitHost.PLAIN. host = self.host, or None when plain_git, or AdapterLookup().git_host(config). An SERegistryError gives a warning and host None. Then links, warnings = await TicketLinkReader(root, host, plain_git).links(the ticket ids).\n6. claims = ClaimFile(root).read(). An error of hscaffold.module.board.claim.exception gives ClaimRegister(), logged at WARNING.\n7. phases = BoardScreenBuilder().phases(records, states, links, claims, phase). When phase is given and phases is empty: console.line(LineKind.REFUSED, PHASE_LINE.format(phase=phase)), return USAGE.\n8. advice = await BoardAdvice(root, config, self.rule).lines(phases, {row.id: row for row in self.outline.roadmap.rows()}).\n9. screen = BoardScreen(project=config.project.name, tool=tool, source=source, data_age_s=data_age_s, tool_unread=tool_unread, phases=phases, warnings=warnings, advice=advice).\n10. With as_json: console.write(json.dumps(screen.model_dump(mode=\"json\", by_alias=True), indent=2, sort_keys=True)). Otherwise BoardScreenView(self.console).display(screen). Return SUCCESS.\n\nNo tracked file is ever written. The only write is the cache of step 3, in the Git folder.",
    "done_when": "`uv run pytest tests/module/board -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view` and `uv run mypy src/hscaffold` print no error.",
    "interface": "Models, in hscaffold.model.module.board.view:\n- .enums: BoardDataSource CACHE=\"cache\", FILES=\"files\", LIVE=\"live\"; PullRequestCell FOUND=\"found\", NONE=\"none\", PLAIN_GIT=\"plain-git\", UNKNOWN=\"unknown\".\n- .screen.screen.BoardScreen: project: str, tool: Optional[str]=None, source: BoardDataSource=FILES, data_age_s: Optional[int]=None, tool_unread: bool=False, phases: List[BoardPhaseBlock]=[], warnings: List[str]=[], advice: List[str]=[] (at most 3).\n- .phase.phase.BoardPhaseBlock, .ticket.ticket.BoardTicketLine and .link.link.BoardLink: as named in the classes below.\n\nCollaborators it uses, each in its own module:\n- hscaffold.module.board.view.state.state.TicketStateReader(root, config): async states(records, cache) -> Dict[str, TicketState].\n- hscaffold.module.board.view.link.link.TicketLinkReader(root, host: Optional[GitHostAdapter], plain_git: bool): async links(tickets) -> Tuple[Dict[str, BoardLink], List[str]]. Its warning is \"The Git host {adapter} could not be read: the pull request cells are unknown.\"\n- hscaffold.module.board.view.sync.sync.BoardSync(adapter, cache_file): sync(cache) -> Optional[BoardCache], None when the tool cannot be read.\n- hscaffold.module.board.view.advice.advice.BoardAdvice(root, config, rule): async lines(phases, rows) -> List[str].\n- hscaffold.module.board.view.screen.screen.BoardScreenBuilder(): phases(records, states, links, claims, phase) -> List[BoardPhaseBlock].\n- hscaffold.core.terminal.output.view.board.board.BoardScreenView(console): display(screen). Its lines: NO_TOOL_LINE \"No project-management tool is configured. Columns are computed from the files.\", EMPTY_LINE \"The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create.\", TOOL_UNREAD_LINE \"{tool} could not be read. Showing the cache, {age} old.\", age \"2 days\" for 172800 s, PLAIN_GIT_CELL \"PR none (plain Git), branch {branch}\" and UNKNOWN_CELL \"PR unknown\".\n- Existing: hscaffold.module.board.flow.BoardFlow(root, console) with harness() -> HarnessConfig, which raises SEBoardConfigRefused or SEBoardModuleOff; hscaffold.module.board.board.outline.outline.BoardOutline(root) with records() -> List[BoardRecord], which raises SEBoardCreationRoadmapMissing or SEBoardCreationRoadmapMalformed (hscaffold.module.board.board.exception), and with .roadmap.rows() -> List[RoadmapTicketRow]; hscaffold.module.board.move.cache.cache.BoardCacheFile(root); hscaffold.module.board.claim.file.file.ClaimFile(root).read() -> ClaimRegister; hscaffold.module.board.column.column.BoardColumn().mapping(config); hscaffold.extension.adapter.lookup.lookup.AdapterLookup with project_tool(config, mapping) and git_host(config), which raise SERegistryError; hscaffold.core.exception.enums.ExitCode SUCCESS=0, FAILURE=1, USAGE=2; hscaffold.model.core.config.pm.enums.ProjectManagementTool.NONE; hscaffold.model.core.config.git.enums.GitHost.PLAIN.\n\nModule hscaffold.module.board.view.view: class BoardView(BoardFlow).\n\nClassVars:\n- SYNC_LINE: ClassVar[str] = \"Syncing the board with {tool}...\"\n- ERROR_LINE: ClassVar[str] = \"The board cannot be read: no cache, no tool and no roadmap.\"\n- PHASE_LINE: ClassVar[str] = \"No phase {phase} in the roadmap.\"\n\ndef __init__(self, root: Path, plain: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, host: Optional[GitHostAdapter] = None, cache_file: Optional[BoardCacheFile] = None, outline: Optional[BoardOutline] = None, rule: Optional[StartRule] = None, logger: Optional[Logger] = None) -> None\n- console defaults to TerminalConsole(ModeProbe(plain=plain)).\n- adapter and host default to None: built from harness.yaml only when needed.\n- cache_file defaults to BoardCacheFile(root), outline to BoardOutline(root), and rule to None (BoardAdvice's default).\n\ndef entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None\n- When subcommand is not None, it logs at DEBUG and returns without calling leave.\n- Otherwise it calls leave(int(asyncio.run(self.show(sync, phase, as_json)))).\n\nasync def show(self, sync: bool = False, phase: Optional[str] = None, as_json: bool = False) -> ExitCode\n1. config = self.harness(). Its exceptions propagate, as in the other board commands.\n2. records = self.outline.records().\n   - SEBoardCreationRoadmapMissing: display BoardScreen(project=config.project.name, tool=...) with no phases, which prints the empty line, and return SUCCESS.\n   - SEBoardCreationRoadmapMalformed: console.line(LineKind.FAILED, ERROR_LINE), then console.line(LineKind.INFORMATION, error.cause), and return FAILURE.\n3. Tool:\n   - When config.project_management.tool is ProjectManagementTool.NONE: tool=None, cache=BoardCache(), source FILES, and the cache file is never read.\n   - Otherwise: tool = config.project_management.tool.value, cache = cache_file.read(), source CACHE when it has entries, else FILES. data_age_s = the whole seconds between now (UTC) and the cache file's mtime, None when the file is missing.\n   - With sync: console.line(LineKind.RUNNING, SYNC_LINE.format(tool=tool)); adapter = self.adapter or AdapterLookup().project_tool(config, BoardColumn().mapping(config)). An SERegistryError gives tool_unread=True and its cause as a warning. fresh = BoardSync(adapter, cache_file).sync(cache): None gives tool_unread=True and the cache kept; otherwise cache=fresh, source LIVE and data_age_s None.\n   - Without sync, the tool is never built or called.\n4. states = await TicketStateReader(root, config).states(records, cache).\n5. Host: plain_git = config.git.host is GitHost.PLAIN. host = self.host, or None when plain_git, or AdapterLookup().git_host(config). An SERegistryError gives a warning and host None. Then links, warnings = await TicketLinkReader(root, host, plain_git).links(the ticket ids).\n6. claims = ClaimFile(root).read(). An error of hscaffold.module.board.claim.exception gives ClaimRegister(), logged at WARNING.\n7. phases = BoardScreenBuilder().phases(records, states, links, claims, phase). When phase is given and phases is empty: console.line(LineKind.REFUSED, PHASE_LINE.format(phase=phase)), return USAGE.\n8. advice = await BoardAdvice(root, config, self.rule).lines(phases, {row.id: row for row in self.outline.roadmap.rows()}).\n9. screen = BoardScreen(project=config.project.name, tool=tool, source=source, data_age_s=data_age_s, tool_unread=tool_unread, phases=phases, warnings=warnings, advice=advice).\n10. With as_json: console.write(json.dumps(screen.model_dump(mode=\"json\", by_alias=True), indent=2, sort_keys=True)). Otherwise BoardScreenView(self.console).display(screen). Return SUCCESS.\n\nNo tracked file is ever written. The only write is the cache of step 3, in the Git folder.",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "The hscaffold board command and its options",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K17"
    ],
    "files": [
      "src/hscaffold/command/board/show/__init__.py",
      "src/hscaffold/command/board/show/show.py",
      "src/hscaffold/command/board/board.py"
    ],
    "brief": "Write `ShowCommand` in `src/hscaffold/command/board/show/show.py`, and wire it into `BoardCommand`, exactly as `interface` pins it and as K09's tests in `tests/command/board/show/` check it. `hscaffold board` with no subcommand then shows the board, with `--sync`, `--plain`, `--phase <id>` and `--json`, while `branches`, `prune`, `create` and `publish` keep working.\n\nThe file goes in a `show/` sub-folder because `src/hscaffold/command/board/` already holds five Python files (AGENT.md, File shape).\n\nRules:\n- A command class holds no logic: no `if`, loop, `try`, `with` or comprehension (`command-logic`). It calls `BoardView.entry`, which decides whether to run.\n- Typer is used only in `command/`.\n- Follow AGENT.md: banners, Google docstrings, the logger stored by the class.\n- Do not edit `src/hscaffold/command/README.md`, which T5.18 holds.\n\nThe pages are:\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- REQ-T09-03: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md\n- The repository layout: docs/specs/03-technical/repository-layout.md\n\nChange no test (TKT-19).\n\nInterface (the tests and the code meet on it): Existing names it is built on:\n- hscaffold.command.lifecycle.lifecycle.LifecycleCommand: NAME, HELP; _roots() -> ScopeRoots(project, home); callback() -> Callable[..., None]; register(app: typer.Typer) -> None.\n- hscaffold.command.board.board.BoardCommand: NAME = \"board\"; HELP; register(app).\n\nCollaborator it calls: hscaffold.module.board.view.view.BoardView(root: Path, plain: bool = False, ...) with def entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None. entry shows the board and calls leave(code) only when subcommand is None.\n\nModule hscaffold.command.board.show.show: class ShowCommand(LifecycleCommand). It holds no logic: no branch, loop, try, with or comprehension.\n\nClassVars:\n- NAME: ClassVar[str] = \"board\"\n- HELP: ClassVar[str] = \"Show the board: per phase, each ticket under its column, with its worktree and pull request.\"\n- SYNC_HELP: ClassVar[str] = \"Recompute the columns from the project-management tool first, and refresh the local cache.\"\n- PLAIN_HELP: ClassVar[str] = \"Print plain text, with no colour, icon or box drawing.\"\n- PHASE_HELP: ClassVar[str] = \"Show only this phase, such as P6.\"\n- JSON_HELP: ClassVar[str] = \"Print the board as JSON for a script.\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: returns self.show.\n- def register(self, app: typer.Typer) -> None: app.callback(invoke_without_command=True, help=self.HELP)(self.show), on the board group.\n- def show(self, ctx: typer.Context, sync: Annotated[bool, typer.Option(\"--sync\", help=ShowCommand.SYNC_HELP)] = False, plain: Annotated[bool, typer.Option(\"--plain\", help=ShowCommand.PLAIN_HELP)] = False, phase: Annotated[Optional[str], typer.Option(\"--phase\", help=ShowCommand.PHASE_HELP)] = None, as_json: Annotated[bool, typer.Option(\"--json\", help=ShowCommand.JSON_HELP)] = False) -> None. Its body is a debug log, then BoardView(self._roots().project, plain).entry(ctx.invoked_subcommand, ctx.exit, sync, phase, as_json).\n\nhscaffold.command.board.board.BoardCommand changes:\n- It gains the attribute show (ShowCommand), built in __init__.\n- register builds the group with typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=False) and calls self.show.register(group) before the other commands.\n- HELP becomes \"Show the board, give each branch its verdict, and delete the ones that are done.\"\n- Everything else is unchanged.",
    "done_when": "`uv run pytest tests/command -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/command/board` and `uv run mypy src/hscaffold` print no error. `uv run hscaffold board --help` lists `--sync`, `--plain`, `--phase` and `--json`.",
    "interface": "Existing names it is built on:\n- hscaffold.command.lifecycle.lifecycle.LifecycleCommand: NAME, HELP; _roots() -> ScopeRoots(project, home); callback() -> Callable[..., None]; register(app: typer.Typer) -> None.\n- hscaffold.command.board.board.BoardCommand: NAME = \"board\"; HELP; register(app).\n\nCollaborator it calls: hscaffold.module.board.view.view.BoardView(root: Path, plain: bool = False, ...) with def entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None. entry shows the board and calls leave(code) only when subcommand is None.\n\nModule hscaffold.command.board.show.show: class ShowCommand(LifecycleCommand). It holds no logic: no branch, loop, try, with or comprehension.\n\nClassVars:\n- NAME: ClassVar[str] = \"board\"\n- HELP: ClassVar[str] = \"Show the board: per phase, each ticket under its column, with its worktree and pull request.\"\n- SYNC_HELP: ClassVar[str] = \"Recompute the columns from the project-management tool first, and refresh the local cache.\"\n- PLAIN_HELP: ClassVar[str] = \"Print plain text, with no colour, icon or box drawing.\"\n- PHASE_HELP: ClassVar[str] = \"Show only this phase, such as P6.\"\n- JSON_HELP: ClassVar[str] = \"Print the board as JSON for a script.\"\n\nMethods:\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def callback(self) -> Callable[..., None]: returns self.show.\n- def register(self, app: typer.Typer) -> None: app.callback(invoke_without_command=True, help=self.HELP)(self.show), on the board group.\n- def show(self, ctx: typer.Context, sync: Annotated[bool, typer.Option(\"--sync\", help=ShowCommand.SYNC_HELP)] = False, plain: Annotated[bool, typer.Option(\"--plain\", help=ShowCommand.PLAIN_HELP)] = False, phase: Annotated[Optional[str], typer.Option(\"--phase\", help=ShowCommand.PHASE_HELP)] = None, as_json: Annotated[bool, typer.Option(\"--json\", help=ShowCommand.JSON_HELP)] = False) -> None. Its body is a debug log, then BoardView(self._roots().project, plain).entry(ctx.invoked_subcommand, ctx.exit, sync, phase, as_json).\n\nhscaffold.command.board.board.BoardCommand changes:\n- It gains the attribute show (ShowCommand), built in __init__.\n- register builds the group with typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=False) and calls self.show.register(group) before the other commands.\n- HELP becomes \"Show the board, give each branch its verdict, and delete the ones that are done.\"\n- Everything else is unchanged.",
    "wave": 5
  },
  {
    "id": "K19",
    "title": "READMEs of the board module, its models and the terminal kit",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/model/module/board/README.md",
      "src/hscaffold/core/terminal/README.md"
    ],
    "brief": "Update three READMEs for the board view (TKT-29), in the shape the `readme` skill gives (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works and a Mermaid diagram.\n\n- `src/hscaffold/module/board/README.md`: add the `view/` package, which is `hscaffold board`, and how its flow works:\n  - the cache and the files;\n  - `--sync` the only write, in the Git folder (BR-F6-02);\n  - the states from the files with no tool (BR-F6-06);\n  - the links through the Git host adapter, unknown when it is down and none on plain Git;\n  - the three advice lines with the start rule (BR-F5-08);\n  - `--phase` and `--json`;\n  - the Empty, Error, Loading and Partial states.\n  Add or extend a Mermaid diagram of that flow.\n- `src/hscaffold/model/module/board/README.md`: add the `view/` models (`BoardLink`, `BoardTicketLine`, `BoardPhaseBlock`, `BoardScreen`, `BoardDataSource`, `PullRequestCell`) and the kebab-case JSON of `--json`.\n- `src/hscaffold/core/terminal/README.md`: add `output/view/board/`, the board screen view: the column icons, names and words, the plain form with one ticket per line, and narrow terminals under 80 columns.\n\nWrite in plain British English, with no em dash. Do not touch `src/hscaffold/command/README.md`, which T5.18 holds and which is a container's README, nor any `.graphify/` folder or `backend/models/importers.yaml`. No graph is drawn (TKT-29).\n\nThe pages are:\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- S-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md\n- BR-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n- REQ-T09-07: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md\n- The repository layout: docs/specs/03-technical/repository-layout.md",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/terminal` print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K20",
    "title": "Tests of the board's state and link result models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/board/view/state/test_state.py",
      "tests/model/module/board/view/state/entry/test_entry.py",
      "tests/model/module/board/view/link/reading/test_reading.py",
      "tests/model/module/board/view/link/reading/entry/test_entry.py"
    ],
    "brief": "The person's rule (AGENT.md, enforced project-wide by T7.05): a publicly exposed method never returns a raw dictionary (`Dict[...]`, `Mapping[...]`, nor a tuple holding one); it returns a Pydantic model. `TicketStateReader.states` returns `Dict[str, TicketState]` and `TicketLinkReader.links` returns `Tuple[Dict[str, BoardLink], List[str]]`: both become the models below.\n\nWrite the tests of the four models pinned in `interface` (1 to 4), before they exist.\n\nFollow AGENT.md, Tests:\n- Each model gets one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Parametrize `test_rejects_bad_values` over every field and its own exception.\n- Add tests of the duplicate-ticket validators, of `BoardStates.state_of` and `ticket_ids` (order kept, None for an unknown ticket), and of `LinkReading.link_of` (BoardLink() for an unknown ticket).\n- Test that `model_dump(mode=\"json\", by_alias=True)` gives kebab-case keys.\n- Assert the specific exceptions, imported from their `exception` packages. No `__init__.py` in `tests/`, no mocks, and tests named as sentences.\n\nThe pages are:\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md\n- The repository layout: docs/specs/03-technical/repository-layout.md\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).\n\nEvery model has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.\n- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).\n- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.\n- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.\n\n2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.\n- entries: List[StateEntry] = []; None becomes [].\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.\n- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.\n- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.\n- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.\n\n3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.\n- roadmap_id: str, required, validated as StateEntry.roadmap_id is.\n- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.\n- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.\n\n4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.\n- entries: List[LinkEntry] = []; None becomes [].\n- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.\n- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.\n- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.\n\n5. The readers and the builder use them (hscaffold.module.board.view):\n- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.\n- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.\n- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).\n- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.\n- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.",
    "done_when": "`uv run pytest tests/model/module/board/view/state tests/model/module/board/view/link/reading -n 2` collects the tests and fails only because the models do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).\n\nEvery model has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.\n- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).\n- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.\n- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.\n\n2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.\n- entries: List[StateEntry] = []; None becomes [].\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.\n- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.\n- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.\n- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.\n\n3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.\n- roadmap_id: str, required, validated as StateEntry.roadmap_id is.\n- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.\n- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.\n\n4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.\n- entries: List[LinkEntry] = []; None becomes [].\n- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.\n- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.\n- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.\n\n5. The readers and the builder use them (hscaffold.module.board.view):\n- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.\n- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.\n- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).\n- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.\n- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.",
    "wave": 1
  },
  {
    "id": "K22",
    "title": "The board's state and link result models",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K20"
    ],
    "files": [
      "src/hscaffold/model/module/board/view/state/__init__.py",
      "src/hscaffold/model/module/board/view/state/state.py",
      "src/hscaffold/model/module/board/view/state/exception/__init__.py",
      "src/hscaffold/model/module/board/view/state/exception/board_states_exceptions.py",
      "src/hscaffold/model/module/board/view/state/entry/__init__.py",
      "src/hscaffold/model/module/board/view/state/entry/entry.py",
      "src/hscaffold/model/module/board/view/state/entry/exception/__init__.py",
      "src/hscaffold/model/module/board/view/state/entry/exception/state_entry_exceptions.py",
      "src/hscaffold/model/module/board/view/link/reading/__init__.py",
      "src/hscaffold/model/module/board/view/link/reading/reading.py",
      "src/hscaffold/model/module/board/view/link/reading/exception/__init__.py",
      "src/hscaffold/model/module/board/view/link/reading/exception/link_reading_exceptions.py",
      "src/hscaffold/model/module/board/view/link/reading/entry/__init__.py",
      "src/hscaffold/model/module/board/view/link/reading/entry/entry.py",
      "src/hscaffold/model/module/board/view/link/reading/entry/exception/__init__.py",
      "src/hscaffold/model/module/board/view/link/reading/entry/exception/link_entry_exceptions.py"
    ],
    "brief": "The person's rule (AGENT.md, enforced project-wide by T7.05): a publicly exposed method never returns a raw dictionary (`Dict[...]`, `Mapping[...]`, nor a tuple holding one); it returns a Pydantic model. `TicketStateReader.states` returns `Dict[str, TicketState]` and `TicketLinkReader.links` returns `Tuple[Dict[str, BoardLink], List[str]]`: both become the models below.\n\nWrite the four models of `interface` (1 to 4), exactly as pinned and as K20's tests check them, one class and one file per entity, laid out as `hscaffold.model.module.board.cache` is.\n\nFollow AGENT.md, Pydantic models and Exceptions: Google docstrings with every attribute under `Attributes:`, models never log, no `@classmethod`, no `Any` or `object`, no `|` union.\n\nChange no test (TKT-19).\n\nThe pages are:\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md\n- The repository layout: docs/specs/03-technical/repository-layout.md\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).\n\nEvery model has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.\n- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).\n- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.\n- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.\n\n2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.\n- entries: List[StateEntry] = []; None becomes [].\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.\n- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.\n- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.\n- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.\n\n3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.\n- roadmap_id: str, required, validated as StateEntry.roadmap_id is.\n- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.\n- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.\n\n4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.\n- entries: List[LinkEntry] = []; None becomes [].\n- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.\n- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.\n- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.\n\n5. The readers and the builder use them (hscaffold.module.board.view):\n- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.\n- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.\n- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).\n- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.\n- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.",
    "done_when": "`uv run pytest tests/model/module/board/view -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/model/module/board/view` and `uv run mypy src/hscaffold` print no error.",
    "interface": "Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).\n\nEvery model has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.\n- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).\n- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.\n- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.\n\n2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.\n- entries: List[StateEntry] = []; None becomes [].\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.\n- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.\n- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.\n- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.\n\n3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.\n- roadmap_id: str, required, validated as StateEntry.roadmap_id is.\n- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.\n- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.\n\n4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.\n- entries: List[LinkEntry] = []; None becomes [].\n- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.\n- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.\n- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.\n\n5. The readers and the builder use them (hscaffold.module.board.view):\n- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.\n- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.\n- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).\n- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.\n- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.",
    "wave": 3
  },
  {
    "id": "K23",
    "title": "The readers and the builder return and take the result models",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K04",
      "K07",
      "K12",
      "K13",
      "K16",
      "K17",
      "K22"
    ],
    "files": [
      "src/hscaffold/module/board/view/state/state.py",
      "src/hscaffold/module/board/view/link/link.py",
      "src/hscaffold/module/board/view/screen/screen.py",
      "src/hscaffold/module/board/view/view.py"
    ],
    "brief": "The person's rule (AGENT.md, enforced project-wide by T7.05): a publicly exposed method never returns a raw dictionary (`Dict[...]`, `Mapping[...]`, nor a tuple holding one); it returns a Pydantic model. `TicketStateReader.states` returns `Dict[str, TicketState]` and `TicketLinkReader.links` returns `Tuple[Dict[str, BoardLink], List[str]]`: both become the models below.\n\nChange the code as `interface` (5) says and as the no-dictionary tests of K03, K04 and K07 check it: `TicketStateReader.states` returns a `BoardStates`, `TicketLinkReader.links` a `LinkReading`, `BoardScreenBuilder.phases` and its `_line` take them, and the view reads the ticket ids and the warnings from them. Keep every behaviour: the same states, links, warnings, logs and screen.\n\nPrivate helpers may keep a local dictionary; no public method returns one. Follow AGENT.md: banners, sync before async, Google docstrings with `Returns:` updated, the logger stored by the class, lazy logs.\n\nChange no test (TKT-19).\n\nThe pages are:\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md\n- The repository layout: docs/specs/03-technical/repository-layout.md\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).\n\nEvery model has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.\n- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).\n- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.\n- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.\n\n2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.\n- entries: List[StateEntry] = []; None becomes [].\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.\n- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.\n- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.\n- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.\n\n3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.\n- roadmap_id: str, required, validated as StateEntry.roadmap_id is.\n- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.\n- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.\n\n4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.\n- entries: List[LinkEntry] = []; None becomes [].\n- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.\n- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.\n- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.\n\n5. The readers and the builder use them (hscaffold.module.board.view):\n- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.\n- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.\n- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).\n- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.\n- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.",
    "done_when": "`uv run pytest tests/module/board tests/model/module/board tests/command/board -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/board/view` and `uv run mypy src/hscaffold` print no error.",
    "interface": "Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).\n\nEvery model has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.\n- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).\n- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.\n- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.\n\n2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.\n- entries: List[StateEntry] = []; None becomes [].\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.\n- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.\n- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.\n- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.\n\n3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.\n- roadmap_id: str, required, validated as StateEntry.roadmap_id is.\n- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.\n- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.\n\n4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.\n- entries: List[LinkEntry] = []; None becomes [].\n- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.\n- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.\n- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.\n\n5. The readers and the builder use them (hscaffold.module.board.view):\n- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.\n- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.\n- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).\n- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.\n- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.",
    "wave": 5
  },
  {
    "id": "K24",
    "title": "READMEs name the board's result models",
    "agent": "doc-writer",
    "depends_on": [
      "K19",
      "K22",
      "K23"
    ],
    "files": [
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/model/module/board/README.md"
    ],
    "brief": "Update two READMEs for the result models of `interface` (TKT-29), in the shape the `readme` skill gives, keeping what K19 wrote:\n- `src/hscaffold/model/module/board/README.md`: add `BoardStates` with `StateEntry`, and `LinkReading` with `LinkEntry`, to the `view/` models, and say that no public method returns a raw dictionary.\n- `src/hscaffold/module/board/README.md`: say that `TicketStateReader` gives a `BoardStates` and `TicketLinkReader` a `LinkReading`, which the screen builder reads; update the Mermaid diagram if it names the dictionaries.\n\nWrite in plain British English, with no em dash. Do not touch any `.graphify/` folder. No graph is drawn (TKT-29).\n\nThe pages are:\n- UC-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md\n- BR-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md\n- E-F6-01: docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md\n- The repository layout: docs/specs/03-technical/repository-layout.md\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).\n\nEvery model has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.\n- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).\n- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.\n- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.\n\n2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.\n- entries: List[StateEntry] = []; None becomes [].\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.\n- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.\n- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.\n- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.\n\n3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.\n- roadmap_id: str, required, validated as StateEntry.roadmap_id is.\n- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.\n- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.\n\n4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.\n- entries: List[LinkEntry] = []; None becomes [].\n- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.\n- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.\n- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.\n\n5. The readers and the builder use them (hscaffold.module.board.view):\n- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.\n- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.\n- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).\n- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.\n- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` print nothing.",
    "interface": "Package hscaffold.model.module.board.view. Pydantic v2 models, never dataclasses, importing only hscaffold.model and hscaffold.core.exception, laid out as BoardCache and CacheEntry are in hscaffold.model.module.board.cache (a folder per entity, its parts in sub-folders, each with its exception package).\n\nEvery model has model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True); every field a Field(description=...) and a @field_validator(..., mode=\"before\") named validate_<field> raising the field's own exception; a missing required field is refused by its own validator, as CacheEntry.validate_required does. Every exception subclasses its model's base exception, which subclasses SEInvalidModelException, and is raised with (cause: str, action: str). Each exception package's __init__.py re-exports its grouped file in a sorted __all__.\n\n1. hscaffold.model.module.board.view.state.entry.entry.StateEntry: the column of one ticket.\n- roadmap_id: str, required, validated as CacheEntry.roadmap_id is (BoardRecord.ROADMAP_ID_PATTERN).\n- state: TicketState (hscaffold.model.extension.adapter.pm.enums), required; a string value is read as its member.\n- Exceptions in hscaffold.model.module.board.view.state.entry.exception (state_entry_exceptions.py): SEInvalidStateEntryException, SEStateEntryInvalidRoadmapId, SEStateEntryInvalidState.\n\n2. hscaffold.model.module.board.view.state.state.BoardStates: the column of each ticket of the board, in the order of the records.\n- entries: List[StateEntry] = []; None becomes [].\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SEBoardStatesDuplicateTicket.\n- def state_of(self, roadmap_id: str) -> Optional[TicketState]: the state of that ticket, or None when it has no entry.\n- def ticket_ids(self) -> List[str]: the roadmap ids of the entries, in their order.\n- Exceptions in hscaffold.model.module.board.view.state.exception (board_states_exceptions.py): SEInvalidBoardStatesException, SEBoardStatesDuplicateTicket, SEBoardStatesInvalidEntries.\n\n3. hscaffold.model.module.board.view.link.reading.entry.entry.LinkEntry: the link of one ticket.\n- roadmap_id: str, required, validated as StateEntry.roadmap_id is.\n- link: BoardLink (hscaffold.model.module.board.view.link.link), required; a dictionary is read as a BoardLink.\n- Exceptions in hscaffold.model.module.board.view.link.reading.entry.exception (link_entry_exceptions.py): SEInvalidLinkEntryException, SELinkEntryInvalidLink, SELinkEntryInvalidRoadmapId.\n\n4. hscaffold.model.module.board.view.link.reading.reading.LinkReading: the links read for the board, and the warnings of the reading.\n- entries: List[LinkEntry] = []; None becomes [].\n- warnings: List[str] = []; None becomes []; each warning is stripped and an empty one refused.\n- A @model_validator(mode=\"after\") refuses two entries with the same roadmap_id: SELinkReadingDuplicateTicket.\n- def link_of(self, roadmap_id: str) -> BoardLink: the link of that ticket, or BoardLink() when it has no entry.\n- Exceptions in hscaffold.model.module.board.view.link.reading.exception (link_reading_exceptions.py): SEInvalidLinkReadingException, SELinkReadingDuplicateTicket, SELinkReadingInvalidEntries, SELinkReadingInvalidWarnings.\n\n5. The readers and the builder use them (hscaffold.module.board.view):\n- state.state.TicketStateReader: async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates. One entry per record of kind BoardItemKind.TICKET, in the order of the records, with the same state rules as before.\n- link.link.TicketLinkReader: async def links(self, tickets: Sequence[str]) -> LinkReading. One entry per ticket id, in their order, with the same links and warnings as before.\n- screen.screen.BoardScreenBuilder: def phases(self, records, states: BoardStates, links: LinkReading, claims, phase) -> as before. A ticket's state is states.state_of(id), or TicketState.BACKLOG when None; a blocker is still listed when states.state_of(blocker) is not TicketState.DONE; a ticket's link is links.link_of(id).\n- view.view: the ticket ids are states.ticket_ids(), and the warnings take links.warnings.\n- No public method of src/hscaffold/module/board/view/ or src/hscaffold/model/module/board/view/ returns a Dict or a Mapping, nor a tuple holding one.",
    "wave": 7
  }
]
```

</details>
