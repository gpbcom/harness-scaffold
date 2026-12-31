# 🎫 T9.25: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.25`

## 🆕 What changed

- Round 2 (confirm fixes). Both blocking findings from round 1 are fixed, and the fix diff adds no blocking defect.
- `TicketClaim.take`, `hand_over` and `release` now await only the verified account (the Git host) on the event loop. The project-tool calls (read, assignee, find_account, assign, unassign) run in a synchronous helper through `asyncio.to_thread`. A real HTTP project tool can run its own `asyncio.run` there, so `hscaffold claim take/handover/release` works again on a configured board.
- `release_idle` stays synchronous, and the command still calls it directly.
- A test tool, `NetworkTool`, runs `asyncio.run` in each call, so it fails the way a real adapter does on a running loop. Every claim test now runs on it, and three new tests prove each operation completes.
- The command README now gives the real reason `Upgrade.upgrade()` is a coroutine: the own-repository refusal awaits its `GitCommand`.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Git host operations are coroutines, interface version 2 | tests-evidences/pytest.txt (unchanged since round 1) | ✅ Pass |
| 2. Callers await, no thread or `asyncio.run` left for a Git host operation | tests-evidences/pytest.txt. The new `to_thread` serves the PM tool only | ✅ Pass |
| 3. `PlainRepository` and `OwnRepositoryGuard` await a `GitCommand` | tests-evidences/pytest.txt | ✅ Pass |
| 4. A version 1 adapter is refused | tests-evidences/pytest.txt | ✅ Pass |
| 5. Git contract suite passes | tests-evidences/pytest.txt | ✅ Pass |
| 6. Behaviour as today (D47) | `test_a_claim_completes_with_a_tool_that_runs_its_own_event_loop`, `test_a_hand_over_completes_with_a_tool_that_runs_its_own_event_loop`, `test_a_release_completes_with_a_tool_that_runs_its_own_event_loop`. tests-evidences/pytest.txt: 55334 passed. ruff and mypy are clean | ✅ Pass |

## 🔦 Look at first

- The split between the awaited verification and the threaded tool work in `src/hscaffold/module/board/claim/claim.py` (the public `take`, `hand_over`, `release` and the helpers `_take_all`, `_hand_over_one`, `_release_one`). Identity is still settled by `claimant.verified()` before any write. No email or token is logged.
- The stand-in that proves the fix: `tests/module/board/claim/claim/network/tool.py`.

## 🧐 Assumptions accepted

- The thread in `TicketClaim` is for the project tool, not for a Git host operation. This is accepted because AC 2 covers Git host operations only, and the board README says the same.

## 🔜 Follow-ups

- `tests/module/board/claim/claim/conftest.py` now runs every claim test on `NetworkTool`. Say so where a reader would look (the fixture's name or the folder's helpers).
