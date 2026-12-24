# 🎫 T6.14: A card move updates the tickets that waited on it

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- When a ticket's card reaches Done, each ticket whose last prerequisite it was moves from Backlog to Ready in the same move.
- Those extra writes can be spaced under a write limit, and a refused write or a tool that is down is reported in one line and kept pending.
- A new command, `hscaffold board sync`, recomputes every column from the repository, moves each card that differs and closes what is done.
- `hscaffold board sync --dry-run` prints what it would do and writes nothing.
- Neither a move nor a sync changes a tracked file.

## 🏗️ How it works

### A card move

1. **Start:** a ticket command calls the move with a state. It loads the configuration, finds the item, replays pending moves and writes the new column, in [`src/hscaffold/module/board/move/move.py:323-358`](../../../src/hscaffold/module/board/move/move.py#L323-L358).
2. **Follow-up of a move:** only when the card was moved, or the tool degraded the move, the epic and the phase follow, in [`src/hscaffold/module/board/move/move.py:354-355`](../../../src/hscaffold/module/board/move/move.py#L354-L355). On Done, the waiting tickets are then unblocked, and then what is done is closed, in [`src/hscaffold/module/board/move/move.py:264-269`](../../../src/hscaffold/module/board/move/move.py#L264-L269).
3. **Finding the ready tickets:** the blocked tickets are those whose `blocked_by` names the done one, in [`src/hscaffold/module/board/move/waiting/waiting.py:108-112`](../../../src/hscaffold/module/board/move/waiting/waiting.py#L108-L112). One is ready when every prerequisite is Done in the cache and it is open, in Backlog or in no column, in [`src/hscaffold/module/board/move/waiting/waiting.py:124-129`](../../../src/hscaffold/module/board/move/waiting/waiting.py#L124-L129).
4. **Leaving hand-moved cards:** each item is read first, and a closed card or one in another column is left as it is, in [`src/hscaffold/module/board/move/waiting/waiting.py:80-83`](../../../src/hscaffold/module/board/move/waiting/waiting.py#L80-L83).
5. **Pacing the write:** the pace sleeps until one interval has passed since the previous write, in [`src/hscaffold/module/board/move/pace/pace.py:60-73`](../../../src/hscaffold/module/board/move/pace/pace.py#L60-L73). With no limit the interval is zero, and `BoardMove` builds a pace with no limit unless one is passed, in [`src/hscaffold/module/board/move/move.py:112`](../../../src/hscaffold/module/board/move/move.py#L112).
6. **A failing tool:** the first error stops the calls. That ticket and the later ready ones are queued as Ready and named in one line, in [`src/hscaffold/module/board/move/waiting/waiting.py:151-161`](../../../src/hscaffold/module/board/move/waiting/waiting.py#L151-L161). The next move replays them.

### A sync

1. **The command:** `SyncCommand.sync` runs `BoardSync` through `asyncio.run` and leaves with its exit code, in [`src/hscaffold/command/board/sync/sync.py:62-75`](../../../src/hscaffold/command/board/sync/sync.py#L62-L75). The `board` group registers it in [`src/hscaffold/command/board/board.py:77`](../../../src/hscaffold/command/board/board.py#L77).
2. **Early exits:** with no tool, or a board with no item, one line is printed and the exit code is success, in [`src/hscaffold/module/board/sync/sync.py:284-298`](../../../src/hscaffold/module/board/sync/sync.py#L284-L298).
3. **Columns from the repository:** each ticket gets the first state that applies, in [`src/hscaffold/module/board/sync/state/state.py:89-106`](../../../src/hscaffold/module/board/sync/state/state.py#L89-L106): merged is Done, a commit on any branch is In review, a cached Running or In review is kept, then a run journal, a plan, and the prerequisites.
4. **Epics and phases:** they take the state their children give, epics first, in [`src/hscaffold/module/board/sync/state/state.py:154-171`](../../../src/hscaffold/module/board/sync/state/state.py#L154-L171).
5. **Reading the tool:** a tool that cannot be read raises `SEBoardSyncToolFailed` before anything is written, and a refused credential names the command that sets it, in [`src/hscaffold/module/board/sync/sync.py:149-164`](../../../src/hscaffold/module/board/sync/sync.py#L149-L164).
6. **Aligning the cards:** each record is compared with its listed item, in register order, in [`src/hscaffold/module/board/sync/card/card.py:277-311`](../../../src/hscaffold/module/board/sync/card/card.py#L277-L311). A closed item, a card already in place or a missing column needs no write, in [`src/hscaffold/module/board/sync/card/card.py:161-173`](../../../src/hscaffold/module/board/sync/card/card.py#L161-L173). Any other card is paced and moved, or only printed in a dry run, in [`src/hscaffold/module/board/sync/card/card.py:193-213`](../../../src/hscaffold/module/board/sync/card/card.py#L193-L213).
7. **Closing:** a dry run prints the closes it would make and stops there, else `BoardClosing` closes what each done ticket leaves done, in [`src/hscaffold/module/board/sync/sync.py:253-258`](../../../src/hscaffold/module/board/sync/sync.py#L253-L258).
8. **Cache and exit code:** the cache is written only when it differs from the one read, in [`src/hscaffold/module/board/sync/sync.py:215-224`](../../../src/hscaffold/module/board/sync/sync.py#L215-L224). A pending move gives a failing exit code, in [`src/hscaffold/module/board/sync/sync.py:265`](../../../src/hscaffold/module/board/sync/sync.py#L265).

```mermaid
flowchart TD
    move[BoardMove: card reaches Done] --> parents[ParentMove: epic and phase]
    parents --> waiting[WaitingMove: ready tickets to Ready]
    waiting --> pace[WritePace]
    waiting --> closing[BoardClosing]
    command[SyncCommand] --> sync[BoardSync]
    sync --> states[TicketStates: columns from the repository]
    sync --> cards[CardAlignment: cards that differ]
    cards --> pace
    sync -->|not a dry run| closing
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/board/board.py`](../../../src/hscaffold/command/board/board.py) | Modified | [16](../../../src/hscaffold/command/board/board.py#L16), [31](../../../src/hscaffold/command/board/board.py#L31), [50](../../../src/hscaffold/command/board/board.py#L50), [77](../../../src/hscaffold/command/board/board.py#L77) | +4 | −0 |
| [`src/hscaffold/command/board/sync/README.md`](../../../src/hscaffold/command/board/sync/README.md) | Added | [1-151](../../../src/hscaffold/command/board/sync/README.md#L1) | +151 | −0 |
| [`src/hscaffold/command/board/sync/__init__.py`](../../../src/hscaffold/command/board/sync/__init__.py) | Added | [1](../../../src/hscaffold/command/board/sync/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/command/board/sync/sync.py`](../../../src/hscaffold/command/board/sync/sync.py) | Added | [1-75](../../../src/hscaffold/command/board/sync/sync.py#L1) | +75 | −0 |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | Modified | [26](../../../src/hscaffold/module/board/README.md#L26), [79](../../../src/hscaffold/module/board/README.md#L79), [259-265](../../../src/hscaffold/module/board/README.md#L259), [267](../../../src/hscaffold/module/board/README.md#L267), [269](../../../src/hscaffold/module/board/README.md#L269), [288-319](../../../src/hscaffold/module/board/README.md#L288), [564-590](../../../src/hscaffold/module/board/README.md#L564), [850](../../../src/hscaffold/module/board/README.md#L850), [853](../../../src/hscaffold/module/board/README.md#L853), [860-864](../../../src/hscaffold/module/board/README.md#L860), [879](../../../src/hscaffold/module/board/README.md#L879), [removed after 71](../../../src/hscaffold/module/board/README.md#L71) | +78 | −7 |
| [`src/hscaffold/module/board/move/exception/__init__.py`](../../../src/hscaffold/module/board/move/exception/__init__.py) | Modified | [6](../../../src/hscaffold/module/board/move/exception/__init__.py#L6), [12](../../../src/hscaffold/module/board/move/exception/__init__.py#L12) | +2 | −0 |
| [`src/hscaffold/module/board/move/exception/board_move_errors.py`](../../../src/hscaffold/module/board/move/exception/board_move_errors.py) | Modified | [13-16](../../../src/hscaffold/module/board/move/exception/board_move_errors.py#L13) | +4 | −0 |
| [`src/hscaffold/module/board/move/move.py`](../../../src/hscaffold/module/board/move/move.py) | Modified | [38](../../../src/hscaffold/module/board/move/move.py#L38), [41](../../../src/hscaffold/module/board/move/move.py#L41), [57](../../../src/hscaffold/module/board/move/move.py#L57), [62](../../../src/hscaffold/module/board/move/move.py#L62), [94](../../../src/hscaffold/module/board/move/move.py#L94), [105](../../../src/hscaffold/module/board/move/move.py#L105), [112](../../../src/hscaffold/module/board/move/move.py#L112), [250](../../../src/hscaffold/module/board/move/move.py#L250), [264-269](../../../src/hscaffold/module/board/move/move.py#L264) | +14 | −4 |
| [`src/hscaffold/module/board/move/pace/__init__.py`](../../../src/hscaffold/module/board/move/pace/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/move/pace/pace.py`](../../../src/hscaffold/module/board/move/pace/pace.py) | Added | [1-73](../../../src/hscaffold/module/board/move/pace/pace.py#L1) | +73 | −0 |
| [`src/hscaffold/module/board/move/waiting/__init__.py`](../../../src/hscaffold/module/board/move/waiting/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/move/waiting/waiting.py`](../../../src/hscaffold/module/board/move/waiting/waiting.py) | Added | [1-162](../../../src/hscaffold/module/board/move/waiting/waiting.py#L1) | +162 | −0 |
| [`src/hscaffold/module/board/sync/__init__.py`](../../../src/hscaffold/module/board/sync/__init__.py) | Added | [1](../../../src/hscaffold/module/board/sync/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/sync/card/__init__.py`](../../../src/hscaffold/module/board/sync/card/__init__.py) | Added | [1](../../../src/hscaffold/module/board/sync/card/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/sync/card/card.py`](../../../src/hscaffold/module/board/sync/card/card.py) | Added | [1-332](../../../src/hscaffold/module/board/sync/card/card.py#L1) | +332 | −0 |
| [`src/hscaffold/module/board/sync/exception/__init__.py`](../../../src/hscaffold/module/board/sync/exception/__init__.py) | Added | [1-8](../../../src/hscaffold/module/board/sync/exception/__init__.py#L1) | +8 | −0 |
| [`src/hscaffold/module/board/sync/exception/board_sync_errors.py`](../../../src/hscaffold/module/board/sync/exception/board_sync_errors.py) | Added | [1-12](../../../src/hscaffold/module/board/sync/exception/board_sync_errors.py#L1) | +12 | −0 |
| [`src/hscaffold/module/board/sync/state/__init__.py`](../../../src/hscaffold/module/board/sync/state/__init__.py) | Added | [1](../../../src/hscaffold/module/board/sync/state/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/sync/state/state.py`](../../../src/hscaffold/module/board/sync/state/state.py) | Added | [1-171](../../../src/hscaffold/module/board/sync/state/state.py#L1) | +171 | −0 |
| [`src/hscaffold/module/board/sync/sync.py`](../../../src/hscaffold/module/board/sync/sync.py) | Added | [1-298](../../../src/hscaffold/module/board/sync/sync.py#L1) | +298 | −0 |
| [`tests/command/board/sync/test_sync.py`](../../../tests/command/board/sync/test_sync.py) | Added | [1-51](../../../tests/command/board/sync/test_sync.py#L1) | +51 | −0 |
| [`tests/module/board/move/exception/test_board_move_errors.py`](../../../tests/module/board/move/exception/test_board_move_errors.py) | Modified | [10-14](../../../tests/module/board/move/exception/test_board_move_errors.py#L10), [16](../../../tests/module/board/move/exception/test_board_move_errors.py#L16), [26-28](../../../tests/module/board/move/exception/test_board_move_errors.py#L26) | +9 | −2 |
| [`tests/module/board/move/move/waiting/conftest.py`](../../../tests/module/board/move/move/waiting/conftest.py) | Added | [1-98](../../../tests/module/board/move/move/waiting/conftest.py#L1) | +98 | −0 |
| [`tests/module/board/move/move/waiting/stand_in_paced.py`](../../../tests/module/board/move/move/waiting/stand_in_paced.py) | Added | [1-40](../../../tests/module/board/move/move/waiting/stand_in_paced.py#L1) | +40 | −0 |
| [`tests/module/board/move/move/waiting/test_pending.py`](../../../tests/module/board/move/move/waiting/test_pending.py) | Added | [1-49](../../../tests/module/board/move/move/waiting/test_pending.py#L1) | +49 | −0 |
| [`tests/module/board/move/move/waiting/test_ready.py`](../../../tests/module/board/move/move/waiting/test_ready.py) | Added | [1-48](../../../tests/module/board/move/move/waiting/test_ready.py#L1) | +48 | −0 |
| [`tests/module/board/move/move/waiting/test_spacing.py`](../../../tests/module/board/move/move/waiting/test_spacing.py) | Added | [1-46](../../../tests/module/board/move/move/waiting/test_spacing.py#L1) | +46 | −0 |
| [`tests/module/board/move/move/waiting/test_tracked.py`](../../../tests/module/board/move/move/waiting/test_tracked.py) | Added | [1-46](../../../tests/module/board/move/move/waiting/test_tracked.py#L1) | +46 | −0 |
| [`tests/module/board/move/pace/test_pace.py`](../../../tests/module/board/move/pace/test_pace.py) | Added | [1-56](../../../tests/module/board/move/pace/test_pace.py#L1) | +56 | −0 |
| [`tests/module/board/move/waiting/test_waiting.py`](../../../tests/module/board/move/waiting/test_waiting.py) | Added | [1-276](../../../tests/module/board/move/waiting/test_waiting.py#L1) | +276 | −0 |
| [`tests/module/board/sync/card/test_card.py`](../../../tests/module/board/sync/card/test_card.py) | Added | [1-305](../../../tests/module/board/sync/card/test_card.py#L1) | +305 | −0 |
| [`tests/module/board/sync/exception/test_board_sync_errors.py`](../../../tests/module/board/sync/exception/test_board_sync_errors.py) | Added | [1-35](../../../tests/module/board/sync/exception/test_board_sync_errors.py#L1) | +35 | −0 |
| [`tests/module/board/sync/state/conftest.py`](../../../tests/module/board/sync/state/conftest.py) | Added | [1-77](../../../tests/module/board/sync/state/conftest.py#L1) | +77 | −0 |
| [`tests/module/board/sync/state/test_state.py`](../../../tests/module/board/sync/state/test_state.py) | Added | [1-105](../../../tests/module/board/sync/state/test_state.py#L1) | +105 | −0 |
| [`tests/module/board/sync/sync/conftest.py`](../../../tests/module/board/sync/sync/conftest.py) | Added | [1-147](../../../tests/module/board/sync/sync/conftest.py#L1) | +147 | −0 |
| [`tests/module/board/sync/sync/test_close.py`](../../../tests/module/board/sync/sync/test_close.py) | Added | [1-112](../../../tests/module/board/sync/sync/test_close.py#L1) | +112 | −0 |
| [`tests/module/board/sync/sync/test_dry_run.py`](../../../tests/module/board/sync/sync/test_dry_run.py) | Added | [1-47](../../../tests/module/board/sync/sync/test_dry_run.py#L1) | +47 | −0 |
| [`tests/module/board/sync/sync/test_repair.py`](../../../tests/module/board/sync/sync/test_repair.py) | Added | [1-108](../../../tests/module/board/sync/sync/test_repair.py#L1) | +108 | −0 |
| [`tests/module/board/sync/sync/test_second_run.py`](../../../tests/module/board/sync/sync/test_second_run.py) | Added | [1-69](../../../tests/module/board/sync/sync/test_second_run.py#L1) | +69 | −0 |
| [`tests/module/board/sync/sync/test_tool.py`](../../../tests/module/board/sync/sync/test_tool.py) | Added | [1-95](../../../tests/module/board/sync/sync/test_tool.py#L1) | +95 | −0 |
| **40 files** | | | **+3207** | **−13** |
<!-- /changes -->

- [`src/hscaffold/command/board/board.py`](../../../src/hscaffold/command/board/board.py): builds and registers the `sync` command, lines [`50`](../../../src/hscaffold/command/board/board.py#L50) and [`77`](../../../src/hscaffold/command/board/board.py#L77).
- [`src/hscaffold/command/board/sync/sync.py`](../../../src/hscaffold/command/board/sync/sync.py), with its package file and [`src/hscaffold/command/board/sync/README.md`](../../../src/hscaffold/command/board/sync/README.md): the new command and its documentation. It is a sub-folder because `command/board/` already held five Python files.
- [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md), lines [`259-270`](../../../src/hscaffold/module/board/README.md#L259-L270) and [`288-319`](../../../src/hscaffold/module/board/README.md#L288-L319): the waiting step of a move and the new sync section.
- [`src/hscaffold/module/board/move/exception/board_move_errors.py`](../../../src/hscaffold/module/board/move/exception/board_move_errors.py), lines [`15-16`](../../../src/hscaffold/module/board/move/exception/board_move_errors.py#L15-L16), and its package exports: `SEBoardMovePaceInvalid`.
- [`src/hscaffold/module/board/move/move.py`](../../../src/hscaffold/module/board/move/move.py), lines [`112`](../../../src/hscaffold/module/board/move/move.py#L112) and [`264-269`](../../../src/hscaffold/module/board/move/move.py#L264-L269): an optional `pace` argument and the unblocking step.
- [`src/hscaffold/module/board/move/pace/pace.py`](../../../src/hscaffold/module/board/move/pace/pace.py), lines [`31-73`](../../../src/hscaffold/module/board/move/pace/pace.py#L31-L73): `WritePace`, which refuses a limit that is not a whole number of at least one.
- [`src/hscaffold/module/board/move/waiting/waiting.py`](../../../src/hscaffold/module/board/move/waiting/waiting.py), lines [`66-162`](../../../src/hscaffold/module/board/move/waiting/waiting.py#L66-L162): `WaitingMove`.
- [`src/hscaffold/module/board/sync/state/state.py`](../../../src/hscaffold/module/board/sync/state/state.py): `TicketStates`, which reads the repository only.
- [`src/hscaffold/module/board/sync/card/card.py`](../../../src/hscaffold/module/board/sync/card/card.py): `CardAlignment`, which moves the differing cards and lists the closable records.
- [`src/hscaffold/module/board/sync/sync.py`](../../../src/hscaffold/module/board/sync/sync.py): `BoardSync`, the whole flow of the command.
- [`src/hscaffold/module/board/sync/exception/board_sync_errors.py`](../../../src/hscaffold/module/board/sync/exception/board_sync_errors.py), with the package files of the new folders: `SEBoardSyncError` and `SEBoardSyncToolFailed`.
- [`tests/command/board/sync/test_sync.py`](../../../tests/command/board/sync/test_sync.py): the command's help, dry run, no-tool and missing configuration cases.
- [`tests/module/board/move/waiting/test_waiting.py`](../../../tests/module/board/move/waiting/test_waiting.py), [`tests/module/board/move/pace/test_pace.py`](../../../tests/module/board/move/pace/test_pace.py) and [`tests/module/board/move/exception/test_board_move_errors.py`](../../../tests/module/board/move/exception/test_board_move_errors.py): the units of the move.
- [`tests/module/board/move/move/waiting/conftest.py`](../../../tests/module/board/move/move/waiting/conftest.py), [`tests/module/board/move/move/waiting/stand_in_paced.py`](../../../tests/module/board/move/move/waiting/stand_in_paced.py), [`tests/module/board/move/move/waiting/test_ready.py`](../../../tests/module/board/move/move/waiting/test_ready.py), [`tests/module/board/move/move/waiting/test_pending.py`](../../../tests/module/board/move/move/waiting/test_pending.py), [`tests/module/board/move/move/waiting/test_spacing.py`](../../../tests/module/board/move/move/waiting/test_spacing.py) and [`tests/module/board/move/move/waiting/test_tracked.py`](../../../tests/module/board/move/move/waiting/test_tracked.py): the move from end to end with a stand-in tool.
- [`tests/module/board/sync/card/test_card.py`](../../../tests/module/board/sync/card/test_card.py), [`tests/module/board/sync/state/test_state.py`](../../../tests/module/board/sync/state/test_state.py) with [`tests/module/board/sync/state/conftest.py`](../../../tests/module/board/sync/state/conftest.py), and [`tests/module/board/sync/exception/test_board_sync_errors.py`](../../../tests/module/board/sync/exception/test_board_sync_errors.py): the units of the sync.
- [`tests/module/board/sync/sync/conftest.py`](../../../tests/module/board/sync/sync/conftest.py), [`tests/module/board/sync/sync/test_repair.py`](../../../tests/module/board/sync/sync/test_repair.py), [`tests/module/board/sync/sync/test_close.py`](../../../tests/module/board/sync/sync/test_close.py), [`tests/module/board/sync/sync/test_dry_run.py`](../../../tests/module/board/sync/sync/test_dry_run.py), [`tests/module/board/sync/sync/test_second_run.py`](../../../tests/module/board/sync/sync/test_second_run.py) and [`tests/module/board/sync/sync/test_tool.py`](../../../tests/module/board/sync/sync/test_tool.py): the sync from end to end.

## 🧪 How to test it

The move and its waiting tickets:

```bash
uv run pytest tests/module/board/move -n 2
```

The sync and its command:

```bash
uv run pytest tests/module/board/sync -n 2
uv run pytest tests/command/board/sync -n 2
```

## 🧾 Evidence

The code checks ran on the ticket's own changes merged onto `origin/develop` 0ede8e7f62f9.

- [Verdict](tests-evidences/verdict.json): every check passed.
- [Onto develop](tests-evidences/onto-develop.txt): the base the checks ran on.
- [pytest](tests-evidences/pytest.txt): 38592 passed, 59 skipped, 1 warning.
- [mypy](tests-evidences/mypy.txt): no issues in 5961 source files.
- [ruff check](tests-evidences/ruff-check.txt): passed.
- [ruff format](tests-evidences/ruff-format.txt): 38 files already formatted.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit with T5.26.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | The 'How a card moves' flowchart draws `closing --> waiting`, but `BoardMove._follow` runs `WaitingMove` before `BoardClosing` ([`src/hscaffold/module/board/move/move.py:264-269`](../../../src/hscaffold/module/board/move/move.py#L264-L269)). Step 4 of the list has the right order. Draw `done -->\|yes\| waiting --> closing` instead. |
| [`src/hscaffold/module/board/move/move.py`](../../../src/hscaffold/module/board/move/move.py), [`src/hscaffold/module/board/sync/sync.py`](../../../src/hscaffold/module/board/sync/sync.py) | `BoardMove` and `BoardSync` build `WritePace()` with no limit, so the only pacing in production is each adapter's own wait-and-retry (I-T04-01). This is the conservative reading recorded in [TICKET.md](TICKET.md) and it is accepted. Record a follow-up for the adapters to declare their write limit, and for the move and the sync to build `WritePace` from it. |
| [`tests/module/board/sync/sync/test_dry_run.py`](../../../tests/module/board/sync/sync/test_dry_run.py), [`tests/module/board/sync/sync/test_close.py`](../../../tests/module/board/sync/sync/test_close.py) | No test covers a dry run with `board.close-done` off (it should print no 'Would close' line, per K14's decision) or the unwritable-cache path of the sync (`CACHE_LINE`, `ExitCode.FAILURE`, `SYNCED_LINE` still printed). Add both. |
| [`src/hscaffold/module/board/sync/state/state.py`](../../../src/hscaffold/module/board/sync/state/state.py) | `committed()` runs `git log --format=%s --branches --remotes` over the whole history on every sync. Consider bounding it, for example to the commits not on the development branch (`--not <development_branch>`) plus the merged set already read, once the repository's history grows. |
| [`tests/module/board/move/move/waiting/test_tracked.py`](../../../tests/module/board/move/move/waiting/test_tracked.py) | `rows: List[Tuple]` is an unparameterised Tuple. Use the row type of the conftest. |
