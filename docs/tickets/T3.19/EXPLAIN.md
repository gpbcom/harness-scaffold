# 🎫 T3.19: Board moves update the tickets that waited on them

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A move of a ticket to Done also moves to Ready the tickets that waited only on it, with their epics and phases, in the same command.
- The extra moves are spaced by the board's pause, and a write that GitHub refuses is kept pending, never dropped.
- A pending move is made by the next move or by `sync`, and `sync` still repairs any missed or hand-moved card.
- A move that blocks nothing makes the calls it made before, and no tracked file changes.

## 🏗️ How it works

1. **The board builds the picker:** `Board` creates a `DependentMoves` from the ticket graph and the roadmap rows, in [`.claude/scripts/bootstrap_harness/github/board/board.py:115`](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L115).
2. **Own move first:** `Board.move` reads the cached columns, then makes the ticket's own move. If GitHub refuses it, the move is stored in `pending`, saved, logged at ERROR and the `SystemExit` is re-raised unchanged, in [`board.py:582-589`](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L582-L589).
3. **Parents:** the ticket's epic and phase are moved, and their pending entries dropped, in [`board.py:590-594`](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L590-L594).
4. **Pending replay:** moves kept from an earlier refusal are made through `_follow` in [`board.py:595`](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L595).
5. **Dependents:** for a Done move with dependents, the ticket is added to the judge's `done` set and the statuses are recomputed, in [`board.py:596-599`](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L596-L599). `DependentMoves.dependents` lists the tickets whose `deps` hold it, in roadmap order ([`dependent_moves.py:48`](../../../.claude/scripts/bootstrap_harness/github/board/dependents/dependent_moves.py#L48)).
6. **Selection:** `DependentMoves.moves` keeps a dependent only when the judge says Ready and the cache says Backlog (a card in another column is a hand move and stays), then adds their epics, then phases, whose column differs, leaving out the moved ticket's own parents, in [`dependent_moves.py:62-98`](../../../.claude/scripts/bootstrap_harness/github/board/dependents/dependent_moves.py#L62-L98).
7. **Spaced writes:** `_follow` makes each move through `_set_status`, which pauses `HS_BOARD_PAUSE_S`. On the first `SystemExit` it keeps that move and all the moves left in `pending`, saves, reports once and stops, in [`board.py:157-181`](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L157-L181).
8. **Pending lives in the local cache:** `BoardState.pending` is a view on `data["pending"]`, read from the cache ([`board_state.py:59`](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L59), [`board_state.py:121-128`](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L121-L128)). `save` drops it from the tracked file and writes it to the cache only ([`board_state.py:155`](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L155), [`board_state.py:164-168`](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L164-L168)), so BR-F6-02 holds.
9. **Sync empties it:** `place` clears `pending` and saves when it is not empty, in [`board.py:540-542`](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L540-L542).

```mermaid
flowchart LR
  M[move ticket done] --> O[own move] --> P[epic and phase] --> R[replay pending] --> D[DependentMoves.moves] --> F[_follow, paced]
  F -->|refused| K[pending in the local cache]
  K --> R
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.claude/scripts/bootstrap_harness/github/board/board.py`](../../../.claude/scripts/bootstrap_harness/github/board/board.py) | Modified | [12](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L12), [48](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L48), [55-56](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L55), [115](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L115), [157-182](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L157), [540-542](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L540), [565](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L565), [570-576](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L570), [578](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L578), [582-588](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L582), [590-603](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L590) | +64 | −5 |
| [`.claude/scripts/bootstrap_harness/github/board/commands/board_command.py`](../../../.claude/scripts/bootstrap_harness/github/board/commands/board_command.py) | Modified | [39-44](../../../.claude/scripts/bootstrap_harness/github/board/commands/board_command.py#L39) | +6 | −4 |
| [`.claude/scripts/bootstrap_harness/github/board/dependents/__init__.py`](../../../.claude/scripts/bootstrap_harness/github/board/dependents/__init__.py) | Added | ➖ | +0 | −0 |
| [`.claude/scripts/bootstrap_harness/github/board/dependents/dependent_moves.py`](../../../.claude/scripts/bootstrap_harness/github/board/dependents/dependent_moves.py) | Added | [1-98](../../../.claude/scripts/bootstrap_harness/github/board/dependents/dependent_moves.py#L1) | +98 | −0 |
| [`.claude/scripts/bootstrap_harness/github/board/state/board_state.py`](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py) | Modified | [23-24](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L23), [59](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L59), [121-129](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L121), [148-152](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L148), [155](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L155), [164-169](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L164) | +24 | −2 |
| [`docs/harness/rules/tkt-17.md`](../../../docs/harness/rules/tkt-17.md) | Modified | [16-23](../../../docs/harness/rules/tkt-17.md#L16), [43-45](../../../docs/harness/rules/tkt-17.md#L43) | +11 | −5 |
| [`tests/harness/board/dependents/test_dependent_moves.py`](../../../tests/harness/board/dependents/test_dependent_moves.py) | Added | [1-124](../../../tests/harness/board/dependents/test_dependent_moves.py#L1) | +124 | −0 |
| [`tests/harness/board/state/test_board_state.py`](../../../tests/harness/board/state/test_board_state.py) | Added | [1-74](../../../tests/harness/board/state/test_board_state.py#L1) | +74 | −0 |
| [`tests/harness/board/unblocking/helpers.py`](../../../tests/harness/board/unblocking/helpers.py) | Added | [1-157](../../../tests/harness/board/unblocking/helpers.py#L1) | +157 | −0 |
| [`tests/harness/board/unblocking/test_unblocking_moves.py`](../../../tests/harness/board/unblocking/test_unblocking_moves.py) | Added | [1-80](../../../tests/harness/board/unblocking/test_unblocking_moves.py#L1) | +80 | −0 |
| [`tests/harness/board/unblocking/test_unblocking_pacing.py`](../../../tests/harness/board/unblocking/test_unblocking_pacing.py) | Added | [1-101](../../../tests/harness/board/unblocking/test_unblocking_pacing.py#L1) | +101 | −0 |
| [`tests/harness/board/unblocking/test_unblocking_repair.py`](../../../tests/harness/board/unblocking/test_unblocking_repair.py) | Added | [1-49](../../../tests/harness/board/unblocking/test_unblocking_repair.py#L1) | +49 | −0 |
| **12 files** | | | **+788** | **−16** |
<!-- /changes -->

- [`board.py`](../../../.claude/scripts/bootstrap_harness/github/board/board.py), lines [`157-181`](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L157-L181), [`540-542`](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L540-L542), [`564-605`](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L564-L605): `_follow`, the pending clear in `place`, and the new steps of `move`.
- [`dependents/dependent_moves.py`](../../../.claude/scripts/bootstrap_harness/github/board/dependents/dependent_moves.py) and [`dependents/__init__.py`](../../../.claude/scripts/bootstrap_harness/github/board/dependents/__init__.py): the new pure class that picks the extra moves.
- [`state/board_state.py`](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py): the `pending` view and its split between tracked and local files.
- [`commands/board_command.py`](../../../.claude/scripts/bootstrap_harness/github/board/commands/board_command.py), lines [`39-44`](../../../.claude/scripts/bootstrap_harness/github/board/commands/board_command.py#L39-L44): the usage text.
- [`docs/harness/rules/tkt-17.md`](../../../docs/harness/rules/tkt-17.md): the Rule bullet and the Check line describe the unblocking.
- [`tests/harness/board/dependents/test_dependent_moves.py`](../../../tests/harness/board/dependents/test_dependent_moves.py): the picker alone.
- [`tests/harness/board/state/test_board_state.py`](../../../tests/harness/board/state/test_board_state.py): `pending` read, saved and kept out of the tracked file.
- [`tests/harness/board/unblocking/helpers.py`](../../../tests/harness/board/unblocking/helpers.py) with [`test_unblocking_moves.py`](../../../tests/harness/board/unblocking/test_unblocking_moves.py), [`test_unblocking_pacing.py`](../../../tests/harness/board/unblocking/test_unblocking_pacing.py) and [`test_unblocking_repair.py`](../../../tests/harness/board/unblocking/test_unblocking_repair.py): full flows of `board.py` as a child process with `gh` stand-ins that log requests with their time, and refuse writes.

## 🧪 How to test it

```bash
uv run pytest tests/harness/board -n 2
uv run pytest tests/conventions -n 2
```

The first runs the picker, the state and the full-flow tests. The second checks the conventions.

## 🧾 Evidence

- [Harness tests](tests-evidences/pytest-harness.txt): 2816 passed, the existing tests unchanged.
- [Convention tests](tests-evidences/pytest-conventions.txt): 221 passed.
- [Ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Ticket references](tests-evidences/ticket-refs.txt), [merge onto develop](tests-evidences/onto-develop.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md) and [verdict](tests-evidences/verdict.json): all checks pass.

## 🧐 Assumptions accepted

- K01: the moved ticket's own phase is P0 in the fixture, so the exclusion of the own phase is tested separately.
- K01: T1.04 has an empty epic and statuses holds a `''` key, which shows an empty parent is ignored.
- K02: the fixture's [`.claude/github.json`](../../../.claude/github.json) is written by `board_state(repo, {})`, so `BoardState` reads a real tracked state.
- K02: the tracked-file test compares the text after two saves, one without and one with a pending entry, which pins BR-F6-02.
- K02: the start step was not needed for the edit, and `JsonTypes.Object` replaces `Dict[str, object]` as the any-object rule asks.
- K02: the remaining convention failures were in other tasks' files, and `pytest-conventions.txt` shows 221 passed.
- K03: the fixture's dependents share E1.1 and P1, so only T1.02 and T1.03 move as extras.
- K03: the sync variant of the refused-own-move test already passes before the change, and still guards that pending is emptied.
- K03: T1.01 is made Done by committing EXPLAIN.md on develop, as `test_board_sync` does, the repository's own definition of done.
- K04: parents are ordered as all epics, then all phases, since no specification fixes the order.
- K04: `rows[ident]` cannot raise `KeyError`, because the moved IDs come from the roadmap rows.
- K05: `data['pending']` always exists, also for a cache written before this change, as `__init__` defaults it to `{}`.
- K06: after a refused extra move, `board.json` shows the planned column, while replay reads the item status in `board-items.json`, which stays at the old column, so the write is made later.
- K06: the pending replay runs on every move that reaches a project, as "the next move brings the card up to date" says.
- K07: the Rule text was written from the brief and checked against `board.py` and `GithubClient`.
- K07: the Check line names `tests/harness/board/unblocking/`.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`board.py`](../../../.claude/scripts/bootstrap_harness/github/board/board.py), [`test_unblocking_pacing.py`](../../../tests/harness/board/unblocking/test_unblocking_pacing.py) | The parent writes of `Board.move` (lines [590-592](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L590-L592)) run without a guard. If GitHub refuses one after the own move, the command exits non-zero and the dependents' moves are neither computed nor kept pending, and a replayed own Done move brings no dependents. Put the dependent moves in pending before the parent writes, or pass the parents through `_follow` with the same exit code (D47). Add a full-flow test that refuses a parent write. |
| [`board.py`](../../../.claude/scripts/bootstrap_harness/github/board/board.py), [`test_unblocking_pacing.py`](../../../tests/harness/board/unblocking/test_unblocking_pacing.py) | `Board.move` calls `_follow` twice. After a refused replay the dependent moves are still tried and a second "kept pending" line is printed. Make `_follow` return whether it stopped, skip the second call then (keeping those moves pending), and assert "reported once" for the refused own move. |
| [`board.py`](../../../.claude/scripts/bootstrap_harness/github/board/board.py) | The pending replay (line [595](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L595)) writes the stored column unchecked, so it can overwrite a hand move made after the refusal. Check each entry against the cached column first, or drop entries whose card has moved. |
| [`board.py`](../../../.claude/scripts/bootstrap_harness/github/board/board.py) | No caller runs `board.py move --status done`: ticket-run moves to running, ticket-plan to planned, the publisher to review, and the merge relies on `sync`. Record a ticket that wires a Done move (after automerge or in tickets-sync) if the immediate unblocking is wanted. |
| [`test_board_state.py`](../../../tests/harness/board/state/test_board_state.py), [`test_unblocking_pacing.py`](../../../tests/harness/board/unblocking/test_unblocking_pacing.py), [`helpers.py`](../../../tests/harness/board/unblocking/helpers.py) | `a_config` and `write_cache` are module-level functions, `board_state` is imported from `test_board_move.py` and `BACKLOG` is a module constant. Move them to a `helpers.py` beside the tests. Tidying only. |
