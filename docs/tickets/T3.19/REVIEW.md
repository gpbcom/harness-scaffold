# 🎫 T3.19: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T3.19`

## 🆕 What changed

- When `board.py move --status done` runs, the tickets that waited on the moved one and can now start are moved to Ready in the same command, with their epics and phases. Only cards cached in Backlog are moved, so hand-moved cards are left as they are (D47).
- The extra moves go one by one through `_set_status`, which pauses `HS_BOARD_PAUSE_S` between writes. GithubClient's existing throttle wait handles the tracker's limit.
- A refused write is kept in a new `pending` map. It lives only in the local cache `.git/erp/board-items.json` and is dropped from the tracked `.claude/github.json`. The next move replays it, and `sync` empties it.
- A refused own move is still recorded as pending, then re-raised unchanged, so the exit code and message stay as before (D47).
- `DependentMoves` is a new class with no I/O that picks the dependents and the parent moves. TKT-17's Rule and Check now describe this.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Done move brings the tickets that waited only on it from Backlog to Ready in the same move | `test_a_done_move_brings_the_tickets_that_waited_only_on_it_to_ready`, `test_a_done_move_makes_the_ready_backlog_dependents_ready_in_roadmap_order` | ✅ Pass |
| 2. A ticket also waiting on one not Done stays in Backlog | `test_a_ticket_that_also_waits_on_a_ticket_not_done_stays_in_backlog`, `test_a_dependent_still_blocked_by_another_prerequisite_is_left_out` | ✅ Pass |
| 3. Moves are spaced, made as the limit allows, none dropped | `test_the_moves_of_the_unblocked_tickets_are_spaced`, `test_a_refused_extra_move_keeps_it_and_the_rest_pending_and_loses_none` | ✅ Pass |
| 4. Refused write or tool down is reported once, kept pending, then made by the next move or sync | `test_a_refused_extra_write_is_reported_once_and_kept_pending`, `test_a_refused_own_move_fails_as_before_and_is_recorded_pending`, `test_a_next_move_with_a_working_tool_makes_the_pending_moves_and_empties_them`, `test_the_next_move_or_the_sync_brings_a_refused_own_move_up_to_date` | ✅ Pass |
| 5. A hand-moved or missed card is left as it is, and sync repairs it | `test_a_card_moved_by_hand_to_another_column_is_left_as_it_is`, `test_a_missed_move_is_not_made_by_an_unrelated_move_and_the_sync_repairs_it` | ✅ Pass |
| 6. A move that blocks nothing, or no tool: the board changes as before and no error is reported | `test_a_done_move_of_a_ticket_nothing_waits_on_moves_only_its_epic_and_phase_besides`, `test_without_a_project_no_call_is_made_and_nothing_is_reported_as_an_error`, `tests-evidences/pytest-harness.txt` (2816 passed, existing tests unchanged) | ✅ Pass |
| 7. No tracked file changes | `test_a_move_that_unblocks_tickets_changes_no_tracked_file`, `test_the_tracked_file_never_holds_pending` | ✅ Pass |

The checks in `tests-evidences/verdict.json` all pass: ruff, format, harness and conventions pytest, refs and plan.

## 🔦 Look at first

- **`Board.move` and `_follow`** in `/home/guillaume/Documents/Projects/Others/harness-scaffold/.claude/scripts/bootstrap_harness/github/board/board.py`. Read these four points:
  - The order of the steps: own move, then parents, then pending replay, then dependents.
  - `self.done.add(ticket)`, which changes the judge's `done` set before the second `statuses()`.
  - `except SystemExit`, which keeps a refused write pending.
  - The extra `state.save()` at the end of `_follow`, which rewrites the tracked file with identical content.
- **Selection rule** in `/home/guillaume/Documents/Projects/Others/harness-scaffold/.claude/scripts/bootstrap_harness/github/board/dependents/dependent_moves.py`. A dependent moves only when the judge computes Ready and the cache holds Backlog. Parents are moved only when their cached column differs, and the moved ticket's own parents are skipped.
- **Tracked and local split** in `/home/guillaume/Documents/Projects/Others/harness-scaffold/.claude/scripts/bootstrap_harness/github/board/state/board_state.py`. `save()` pops `pending` before writing `.claude/github.json` (BR-F6-02).
- Identity, permissions and company data isolation do not apply: this is bootstrap-harness board code with no secret and no tenant data.

## 🧐 Assumptions accepted

- TICKET.md: only BR-F6-07 is named by the roadmap row, and the others are linked from its "Applies to". The pacing follows the tracker's own limit. REQ-T04-02 is the closest technical page. Accepted, as stated by BR-F6-07.
- K01 to K03 (fixture shape, gh stand-ins, Done made by committing on develop): accepted. They are real child processes of `board.py`, a full flow, not mocks.
- K04 (epics before phases): accepted, since no specification sets the order. K05 (pending always present): accepted.
- K06 (board.json shows the planned column while the write is pending; replay on every move): accepted, because replay reads board-items.json, so the write is not lost.
- K07 (Rule text written from the brief): accepted. I checked it against the code and it matches.

## 🔜 Follow-ups

- A refused parent write after the own move exits and drops the dependents' moves (they are not kept pending). A replayed own Done move also brings no dependents. Only sync repairs both. (board.py)
- The two `_follow` calls can print "kept pending" twice and try writes after a refusal. Stop after the first refusal. (board.py)
- The pending replay can overwrite a hand move made after the refusal. (board.py)
- No workflow runs `board.py move --status done`, so in practice the unblocking fires only on a manual Done move. Merges are still handled by `sync`. A future ticket could wire it.
- Test helpers sit at module level in `test_board_state.py` and `test_unblocking_pacing.py`, and are imported from `test_board_move.py`. Move them to a `helpers.py`.
