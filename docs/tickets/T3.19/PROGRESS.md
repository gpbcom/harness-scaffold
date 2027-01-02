# 🎫 T3.19: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📏 BR-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📝 UC-F6-02 Move a card as its ticket progresses](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📏 BR-F6-02 Moving a card never changes a tracked file](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📌 REQ-T04-02 GitHub Projects](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-11 20:30 | Plan written: 7 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 21:09 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-11 22:30 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-11 22:30 | Wave 1: 3 of 3 tasks done | workers | ✅ |
| 2026-12-11 22:30 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-11 22:30 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-11 22:30 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-11 22:30 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-11 22:30 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-11 22:30 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-11 22:30 | Verify 2 | verifier | ❌ 1 failures |
| 2026-12-11 22:30 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-11 22:30 | Verify 3 | verifier | ✅ passed |
| 2026-12-11 22:30 | Review 1 (full) | reviewer | ✅ 0 blocking, 5 follow-ups |
| 2026-12-11 22:30 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-11 22:45 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-11 22:45 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| .claude/scripts/bootstrap_harness/github/board/board.py tests/harness/board/unblocking/test_unblocking_pacing.py | In Board.move (board.py:590-592), the parent writes of the moved ticket still run without a guard. If GitHub refuses one of them after the own move succeeded, the command exits non-zero and the dependents' extra moves are never computed and never kept pending. Only sync repairs them. In the same way, a refused own Done move keeps only the ticket's own move pending, and when the next move replays it the unblocked tickets do not follow. Put the computed dependent moves in pending before the parent writes, or pass the parents through _follow while keeping the exit code the same (D47). Add a full-flow test that refuses a parent write. |
| .claude/scripts/bootstrap_harness/github/board/board.py tests/harness/board/unblocking/test_unblocking_pacing.py | Board.move calls _follow twice: once for the pending replay and once for the dependents. When the replay is refused, the dependent moves are still tried against the failing tool, and a second 'kept pending' line is printed. So 'reported once' and 'no further write is tried' hold only within one call. Make _follow return whether it stopped, and skip the second call when it did (keep the dependent moves pending). Also assert 'reported once' for the refused own move, which only the extra-move test covers today. |
| .claude/scripts/bootstrap_harness/github/board/board.py | The pending replay (board.py:595, _follow over state.pending) writes the stored column without checking it again. If a person moves the card by hand after the write was refused, the next move overwrites that hand move. Before replaying, check each pending entry against the cached column, or drop entries whose card has moved since. |
| .claude/scripts/bootstrap_harness/github/board/board.py | No caller runs `board.py move --status done`. ticket-run moves cards to running, ticket-plan to planned and the publisher to review, while the merge and the /board skill rely on `sync`. In practice the unblocking runs only through a manual Done move or sync. Record a ticket that wires a Done move (for example after automerge or in tickets-sync) if the immediate unblocking is wanted. |
| tests/harness/board/state/test_board_state.py tests/harness/board/unblocking/test_unblocking_pacing.py tests/harness/board/unblocking/helpers.py | test_board_state.py keeps a_config and write_cache as module-level functions and imports board_state from another test file (test_board_move.py). test_unblocking_pacing.py keeps a BACKLOG module constant. Move these into a helpers.py beside them (tests/harness/board/state/helpers.py, or the existing unblocking/helpers.py for BACKLOG). The convention tests pass, so this is tidying only. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T3.19` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-11 20:16:48 |
| 🕒 Last activity | 2026-12-11 22:45:35 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h28m47s** |
| 🤖 Time with agents working (sum of runs) | 1h04m43s |
| ⏸️ Time between runs (approvals, fixes) | 1h24m03s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **9.71M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 31k · 76k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 72k | 1.07M | 1.44M | **2.59M** |
| 🔵 sonnet | 0k | 78k | 557k | 4.10M | **4.74M** |
| 🟣 opus | 0k | 71k | 216k | 2.10M | **2.38M** |
| **All models** | 0k | 222k | 1.84M | 7.64M | **9.71M** |

### 1. ticket-plan · 2026-12-11 20:16:48 to 20:30:31 · ⏱️ 13m43s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:16:48 | 20:19:30 | 2m42s | 2 |
| Check | 20:19:30 | 20:19:53 | 0m22s | 1 |
| Plan | 20:19:53 | 20:27:56 | 8m03s | 1 |
| Write | 20:27:56 | 20:30:31 | 2m34s | 2 |

Tokens of this run: 0k · 108k · 395k · 1.70M · **2.20M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T3.19 | 🟢 haiku | 20:16:48 | 20:17:54 | 1m05s | 0k | 0k | 30k | 32k | **62k** |
| ✅ ticket-writer T3.19 | 🔵 sonnet | 20:17:55 | 20:19:30 | 1m35s | 0k | 7k | 65k | 369k | **442k** |
| ✅ check TICKET.md T3.19 | 🟢 haiku | 20:19:30 | 20:19:53 | 0m22s | 0k | 0k | 30k | 32k | **63k** |
| ✅ planner T3.19 | 🟣 opus | 20:19:53 | 20:27:56 | 8m03s | 0k | 52k | 108k | 951k | **1.11M** |
| ✅ scribe T3.19 | 🟢 haiku | 20:27:56 | 20:30:17 | 2m20s | 0k | 46k | 126k | 282k | **454k** |
| ✅ check PLAN.md T3.19 | 🟢 haiku | 20:30:18 | 20:30:31 | 0m13s | 0k | 1k | 34k | 30k | **66k** |

### 2. ticket-run · 2026-12-11 21:44:56 to 22:31:46 · ⏱️ 46m50s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 21:44:56 | 21:47:05 | 2m09s | 4 |
| Waves | 21:47:06 | 22:03:49 | 16m43s | 11 |
| Verify | 22:03:49 | 22:27:27 | 23m37s | 6 |
| Review | 22:27:28 | 22:30:25 | 2m57s | 1 |
| Finish | 22:30:25 | 22:31:46 | 1m20s | 5 |

Tokens of this run: 0k · 108k · 1.19M · 5.63M · **6.93M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.19 | 🟢 haiku | 21:44:56 | 21:45:12 | 0m16s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 1/3 T3.19 | 🟢 haiku | 21:45:13 | 21:46:59 | 1m46s | 0k | 0k | 30k | 32k | **63k** |
| ✅ outline 2/3 T3.19 | 🟢 haiku | 21:45:13 | 21:45:59 | 0m46s | 0k | 0k | 30k | 32k | **63k** |
| ✅ outline 3/3 T3.19 | 🟢 haiku | 21:45:13 | 21:47:05 | 1m52s | 0k | 0k | 30k | 32k | **63k** |
| ✅ K01 test-writer | 🔵 sonnet | 21:47:06 | 21:50:01 | 2m54s | 0k | 7k | 43k | 258k | **309k** |
| ✅ K02 test-writer | 🔵 sonnet | 21:47:06 | 21:48:30 | 1m23s | 0k | 4k | 44k | 363k | **412k** |
| ✅ K03 test-writer | 🔵 sonnet | 21:47:06 | 21:50:55 | 3m49s | 0k | 24k | 81k | 715k | **821k** |
| ✅ integrate Waves | 🟢 haiku | 21:50:56 | 21:51:07 | 0m11s | 0k | 0k | 30k | 32k | **63k** |
| ✅ K04 implementer | 🔵 sonnet | 21:51:08 | 21:54:24 | 3m15s | 0k | 6k | 45k | 510k | **562k** |
| ✅ K05 implementer | 🔵 sonnet | 21:51:08 | 21:55:09 | 4m00s | 0k | 3k | 41k | 395k | **439k** |
| ✅ integrate Waves | 🟢 haiku | 21:55:22 | 21:55:27 | 0m04s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K06 implementer | 🔵 sonnet | 21:55:28 | 21:58:25 | 2m57s | 0k | 10k | 57k | 712k | **780k** |
| ✅ integrate Waves | 🟢 haiku | 22:03:20 | 22:03:25 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K07 doc-writer | 🟢 haiku | 22:03:25 | 22:03:43 | 0m17s | 0k | 2k | 35k | 154k | **193k** |
| ✅ integrate Waves | 🟢 haiku | 22:03:43 | 22:03:49 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ verifier round 1 | 🟢 haiku | 22:03:49 | 22:11:12 | 7m22s | 0k | 0k | 73k | 32k | **106k** |
| ❌ K02 test-writer (fix) | 🔵 sonnet | 22:11:12 | 22:11:49 | 0m37s | 0k | 2k | 37k | 227k | **266k** |
| ✅ verifier round 2 | 🟢 haiku | 22:11:50 | 22:21:57 | 10m07s | 0k | 0k | 60k | 9k | **71k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 22:21:57 | 22:23:11 | 1m13s | 0k | 1k | 36k | 190k | **228k** |
| ✅ integrate Verify | 🟢 haiku | 22:23:11 | 22:23:16 | 0m04s | 0k | 0k | 31k | 33k | **64k** |
| ✅ verifier round 3 | 🟢 haiku | 22:23:16 | 22:27:27 | 4m10s | 0k | 0k | 31k | 73k | **105k** |
| ✅ reviewer round 1 | 🟣 opus | 22:27:28 | 22:30:25 | 2m57s | 0k | 18k | 108k | 1.14M | **1.27M** |
| ✅ events T3.19 | 🟢 haiku | 22:30:25 | 22:30:31 | 0m06s | 0k | 1k | 32k | 33k | **67k** |
| ✅ scribe T3.19 | 🟢 haiku | 22:30:32 | 22:30:54 | 0m22s | 0k | 5k | 49k | 125k | **180k** |
| ✅ explainer T3.19 | 🔵 sonnet | 22:30:32 | 22:31:37 | 1m05s | 0k | 10k | 66k | 324k | **401k** |
| ✅ docs check T3.19 1 | 🟢 haiku | 22:31:37 | 22:31:41 | 0m03s | 0k | 0k | 31k | 33k | **64k** |
| ✅ timings T3.19 | 🟢 haiku | 22:31:42 | 22:31:46 | 0m03s | 0k | 0k | 31k | 33k | **64k** |

### 3. ticket-run · 2026-12-11 22:41:25 to 22:45:35 · ⏱️ 4m09s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 22:41:25 | 22:41:47 | 0m21s | 4 |
| Waves | | | not run | 0 |
| Verify | 22:41:47 | 22:45:05 | 3m18s | 1 |
| Review | | | not run | 0 |
| Finish | 22:45:06 | 22:45:35 | 0m29s | 3 |

Tokens of this run: 0k · 5k · 259k · 307k · **573k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.19 | 🟢 haiku | 22:41:25 | 22:41:41 | 0m16s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 1/3 T3.19 | 🟢 haiku | 22:41:42 | 22:41:46 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 2/3 T3.19 | 🟢 haiku | 22:41:42 | 22:41:46 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 3/3 T3.19 | 🟢 haiku | 22:41:42 | 22:41:47 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier round 1 | 🟢 haiku | 22:41:47 | 22:45:05 | 3m18s | 0k | 0k | 31k | 73k | **105k** |
| ✅ events T3.19 | 🟢 haiku | 22:45:06 | 22:45:10 | 0m03s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T3.19 1 | 🟢 haiku | 22:45:11 | 22:45:16 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ integrator finish T3.19 | 🔵 sonnet | 22:45:16 | 22:45:35 | 0m19s | 0k | 0k | 37k | 33k | **71k** |
<!-- /timings -->
