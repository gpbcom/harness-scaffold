# 🎫 T6.02: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T6.02`

## 🆕 What changed

- `harness.yaml` gains two optional sections: `project-management.columns`, which maps the six ticket states to the tool's columns (six default names when absent), and `board.close-done` (default `true`). Existing files load and are written unchanged.
- `BoardMove.step(ticket_id, TicketStep)` is the one call a ticket command makes. It never raises. It first replays the pending moves of other items, moves the card, moves the epic and then the phase to the column their children give, and on Done closes the ticket, the epic, the phase and the milestone that have nothing left open.
- Card columns, closed flags and pending moves live in an untracked cache, `<git-dir>/hscaffold/board-items.json` (sorted JSON, LF line ends). No tracked file is written.
- A tool that is down, a refused credential or a failed parent move prints one line and queues the move. A column the tool lacks prints the state and the column and makes no move. With no tool, nothing is called, printed or written.
- Decision taken at plan approval: the ticket commands do not call `BoardMove` yet, because T5.24 holds `module/ticket/README.md`.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The card goes through Planned, Running, In review, Done in order, for each adapter | `TestOrder::test_the_card_goes_through_planned_running_in_review_and_done_in_that_order` (7 adapter ids), `tests-evidences/pytest.txt` | ✅ Pass through `BoardMove.step`, not through a real ticket command (approved assumption) |
| 2. `git status` shows no change after a move | `TestTracking::test_no_tracked_file_changes_and_the_board_file_keeps_its_bytes` | ✅ Pass |
| 3. Tool unreachable: the run goes on, the move is reported once, kept pending and replayed | `TestUnreachable` (3 tests), `TestPendingReplay` | ✅ Pass at module level. No run journal entry yet (deferred) |
| 4. A missing column: no move, and the message names the state and the column | `TestColumn::test_a_missing_column_makes_no_move_and_names_the_state_and_the_column` | ✅ Pass |
| 5. Last child merged: the epic is Done and closed, then the phase | `TestParentMove::test_the_epic_then_the_phase_move_to_done_when_the_last_ticket_is_done`, `TestBoardClosing::test_the_epic_then_the_phase_then_its_milestone_are_closed` | ✅ Pass |
| 6. An epic whose children only wait is never Running | `TestParentMove::test_an_epic_whose_tickets_are_in_backlog_or_ready_is_never_moved_to_running`, `tests/module/board/column/parent/test_parent.py` | ✅ Pass |
| 7. The assignee is unchanged by a move | `TestOrder::test_the_assignee_of_the_claimed_ticket_is_the_same_after_every_move` | ✅ Pass |
| 8. No tool: no move, no error | `TestNoTool::test_without_a_tool_or_the_module_nothing_is_called_printed_or_written` | ✅ Pass |
| 9. The same moves and cache on every OS | `TestTracking::test_the_cache_file_has_lf_line_ends_and_the_same_bytes_on_two_fresh_repositories`, `TestBoardCacheFile` | ✅ Pass on Linux. Windows and macOS depend on the CI matrix |

Checks: `tests-evidences/verdict.json` (ruff, format, mypy, 35617 tests passed including `tests/convention`, structure, ticket refs), run on the commit of `origin/develop`.

## 🔦 Look at first

- **Nothing calls `BoardMove` yet.** The plan, run, PR-open and merged calls and the run-journal entry are deferred to after T5.24. Make sure a ticket or plan change tracks this: `src/hscaffold/module/board/move/move.py`, `src/hscaffold/module/board/README.md` (which says so).
- **Replay semantics.** A replayed move updates only the replayed item. Its epic and phase are not recomputed, and a replayed Done is not closed: `src/hscaffold/module/board/move/replay/replay.py`.
- **Parent rule.** Done when all children are Done. Running when any child is planned, running or in review, or some are Done. Ready when one is Ready. Backlog otherwise: `src/hscaffold/module/board/column/parent/parent.py`.
- **Closing cascade and `close-done`:** `src/hscaffold/module/board/move/closing/closing.py`, `BoardMove._follow`.
- **Security.** The cache writes no credential. Logs carry only ids, paths and error type names. The console lines quote the adapter's `error.cause`: `src/hscaffold/module/board/move/move.py`, `src/hscaffold/module/board/move/cache/cache.py`. There is no company data in this tool.

## 🧐 Assumptions accepted

- **Ticket commands not wired:** accepted, because the person approved the plan with this assumption raised for their decision. It is a follow-up.
- **No `board sync`; a pending move is replayed by the next move only:** accepted, since no roadmap row names the command.
- **The cache path, column keys, default names, `close-done` and the 10 s limit as Proposed:** accepted, followed as written.
- **A missing or damaged cache starts empty, with a warning:** accepted, since the full rebuild belongs to sync.
- **Reported once = one console line, and a failed replay is logged at WARNING only:** accepted, and tested.
- **The same state with nothing pending gives `unchanged` and makes no call:** accepted, as the reliability budget asks.
- **A child with no cache entry counts as Backlog:** accepted as the conservative choice.
- **A Degradation is recorded as moved, with one warning. A refused close is reported and not queued:** accepted.
- **Only four `TicketStep`s, and no first column for a new item:** accepted, both out of the ACs.
- **K05 `assert record is not None`, and K06 stripping the path before the leak check:** accepted. Both keep the pinned interfaces, and the K06 blind spot is negligible.

## 🔜 Follow-ups

- Make the four `BoardMove.step` calls from the ticket commands, write the UC-F6-02 4a run-journal entry, and add one end-to-end test of a real ticket run.
- After a successful replay, recompute the replayed item's parents, and close it when it is Done.
- `ParentMove`: do not queue a `SEProjectToolColumnError` (UC-F6-02 4c), which is otherwise retried forever.
- Fix the docstring of `BoardMoveOutcome.DEGRADED`: it is not "could not be reached".
- With `modules.board: false`, every step logs at ERROR through `BoardFlow.harness`. Log it at DEBUG on the move path.
- Merge the two near-identical `StandInTool` test doubles.
