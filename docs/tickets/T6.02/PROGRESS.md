# T6.02: Progress

**Status:** 📋 Planned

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

## 📝 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-23 10:17 | Plan written: 16 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-23 10:19 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-23 16:47 | Integrate (Waves) | runner | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-23 16:47 | Wave 1: 6 of 6 tasks done | workers | ✅ |
| 2026-12-23 16:47 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-23 16:47 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-23 16:47 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-23 16:47 | Wave 3: 4 of 4 tasks done | workers | ✅ |
| 2026-12-23 16:47 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 16:47 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 16:47 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 16:47 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 16:47 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-23 16:47 | Stopped: environment problem (missing tool or module, Playwright timeouts on an overloaded machine, or checks.py past its Bash timeout), the person fixes the environment and re-runs. Open: checks.py : checks.py did not end within the Bash timeout | workflow | ❌ |
| 2026-12-23 16:47 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T6.02 on feature/T6.02; /ticket-run T6.02 continues it | workflow | ⚠️ |
| 2026-12-23 18:02 | Verify 1 | verifier | ❌ 3 failures |
| 2026-12-23 18:02 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-23 18:02 | Verify 2 | verifier | ✅ passed |
| 2026-12-23 18:02 | Review 1 (full) | reviewer | ✅ 0 blocking, 6 follow-ups |
| 2026-12-23 18:02 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-23 18:44 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-23 18:44 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/module/ticket/run/run.py src/hscaffold/module/ticket/README.md tests/module/ticket/run/test_run.py` | No ticket command calls BoardMove.step yet: the plan, run-started, pull-request-open and merged calls, and the run-journal entry of a failed move (UC-F6-02 4a), are left out because T5.24 holds `src/hscaffold/module/ticket/README.md`. The person approved this when they approved the plan, so it does not block. Record a follow-up ticket, or a plan change once T5.24 has merged, that makes the four calls, writes the journal entry and tests one real ticket run end to end. Until then no card moves in real use. |
| `src/hscaffold/module/board/move/replay/replay.py src/hscaffold/module/board/move/move.py tests/module/board/move/replay/test_replay.py` | A pending move that a later move replays does not recompute the parents of the replayed item, and does not close it when the replayed state is Done. If the last ticket of an epic merged while the tool was down, the epic stays where it was and stays open until another move in that epic, or a future sync. After a successful replay, follow the replayed item's parents (`ParentMove.follow`), then close it if it is Done (`BoardClosing.close`). |
| `src/hscaffold/module/board/move/parent/parent.py src/hscaffold/module/board/move/replay/replay.py` | `ParentMove._move` puts every `SEProjectToolError` in the queue, `SEProjectToolColumnError` included. A parent whose column is missing on the tool is then retried, and fails, on every later move. Handle the column error the way `BoardMove._send` does: report it, do not queue it, and drop a pending move that fails for that reason. |
| `src/hscaffold/model/module/board/move/enums.py` | The docstring of `BoardMoveOutcome.DEGRADED` says 'The board tool could not be reached.' In `BoardMove` it means the tool answered with a Degradation: it cannot make the move itself, and the state is recorded anyway. Unreachable is PENDING. Fix the wording. |
| `src/hscaffold/module/board/move/move.py src/hscaffold/module/board/flow.py` | When `modules.board` is false, `BoardMove._config` goes through `BoardFlow.harness`, which logs at ERROR before it raises `SEBoardModuleOff`. A board that is switched off is a normal state, so every ticket step would write an ERROR line. Check `modules.board` before loading through `harness()`, or log the module-off case at DEBUG on this path. |
| `tests/module/board/column/stand_in_tool.py tests/module/board/move/stand_in_tool.py` | There are two `StandInTool` test doubles, almost the same, in two folders. Keep one (the move one is a superset) and import it from both test folders. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T6.02` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-23 10:01:45 |
| 🕒 Last activity | 2026-12-23 18:45:03 |
| ⏱️ **Overall ticket time** (first start to last activity) | **8h43m18s** |
| 🤖 Time with agents working (sum of runs) | 2h58m01s |
| ⏸️ Time between runs (approvals, fixes) | 5h45m16s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **20.18M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 32k · 38k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 83k | 1.67M | 3.44M | **5.19M** |
| 🔵 sonnet | 0k | 160k | 1.35M | 7.14M | **8.65M** |
| 🟣 opus | 0k | 104k | 338k | 5.90M | **6.34M** |
| **All models** | 0k | 349k | 3.36M | 16.47M | **20.18M** |

### 1. ticket-plan · 2026-12-23 10:01:45 to 10:17:21 · ⏱️ 15m35s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 10:01:45 | 10:04:03 | 2m18s | 3 |
| Check | 10:04:03 | 10:04:13 | 0m09s | 1 |
| Plan | 10:04:13 | 10:16:53 | 12m40s | 1 |
| Write | 10:16:54 | 10:17:21 | 0m27s | 2 |

Tokens of this run: 0k · 108k · 527k · 5.49M · **6.12M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T6.02 | 🟢 haiku | 10:01:45 | 10:01:54 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ claim T6.02 | 🟢 haiku | 10:01:55 | 10:02:04 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ ticket-writer T6.02 | 🔵 sonnet | 10:02:04 | 10:04:03 | 1m58s | 0k | 13k | 144k | 884k | **1.04M** |
| ✅ check TICKET.md T6.02 | 🟢 haiku | 10:04:03 | 10:04:13 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T6.02 | 🟣 opus | 10:04:13 | 10:16:53 | 12m40s | 0k | 91k | 220k | 4.43M | **4.74M** |
| ✅ plan.py write T6.02 | 🟢 haiku | 10:16:54 | 10:17:00 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T6.02 | 🟢 haiku | 10:17:01 | 10:17:21 | 0m20s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2026-12-23 15:36:00 to 16:47:17 · ⏱️ 1h11m17s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:36:00 | 15:36:37 | 0m37s | 4 |
| Waves | 15:36:38 | 16:27:25 | 50m47s | 26 |
| Verify | 16:27:26 | 16:47:08 | 19m41s | 3 |
| Review | | | not run | 0 |
| Finish | 16:47:08 | 16:47:17 | 0m09s | 1 |

Tokens of this run: 0k · 166k · 1.62M · 7.49M · **9.29M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.02 | 🟢 haiku | 15:36:00 | 15:36:30 | 0m30s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T6.02 | 🟢 haiku | 15:36:31 | 15:36:36 | 0m05s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 2/3 T6.02 | 🟢 haiku | 15:36:31 | 15:36:37 | 0m06s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 3/3 T6.02 | 🟢 haiku | 15:36:31 | 15:36:36 | 0m05s | 0k | 1k | 32k | 33k | **67k** |
| ✅ K01 test-writer | 🔵 sonnet | 15:36:38 | 15:37:32 | 0m54s | 0k | 6k | 47k | 180k | **234k** |
| ✅ K02 test-writer | 🔵 sonnet | 15:36:39 | 15:37:32 | 0m53s | 0k | 6k | 64k | 347k | **418k** |
| ✅ K03 test-writer | 🔵 sonnet | 15:36:39 | 15:37:34 | 0m54s | 0k | 0k | 0k | 0k | **0k** |
| ✅ K04 test-writer | 🔵 sonnet | 15:36:40 | 15:37:34 | 0m53s | 0k | 0k | 0k | 0k | **0k** |
| ✅ K05 test-writer | 🔵 sonnet | 15:36:41 | 15:37:34 | 0m52s | 0k | 0k | 0k | 0k | **0k** |
| ✅ K06 test-writer | 🔵 sonnet | 15:36:42 | 15:37:33 | 0m51s | 0k | 0k | 0k | 0k | **0k** |
| ✅ K03 test-writer | 🔵 sonnet | 15:39:34 | 15:43:59 | 4m25s | 0k | 10k | 60k | 187k | **258k** |
| ✅ K04 test-writer | 🔵 sonnet | 15:39:34 | 15:48:16 | 8m41s | 0k | 8k | 72k | 340k | **421k** |
| ✅ K05 test-writer | 🔵 sonnet | 15:39:34 | 15:47:20 | 7m46s | 0k | 26k | 126k | 1.17M | **1.32M** |
| ✅ K06 test-writer | 🔵 sonnet | 15:39:34 | 15:42:41 | 3m07s | 0k | 5k | 56k | 194k | **256k** |
| ✅ integrate Waves | 🟢 haiku | 15:48:16 | 15:48:27 | 0m11s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K07 implementer | 🔵 sonnet | 15:48:29 | 16:01:18 | 12m48s | 0k | 6k | 62k | 343k | **412k** |
| ✅ K08 implementer | 🔵 sonnet | 15:48:29 | 15:59:02 | 10m33s | 0k | 7k | 64k | 478k | **549k** |
| ✅ K09 implementer | 🔵 sonnet | 15:48:30 | 15:54:25 | 5m54s | 0k | 11k | 69k | 318k | **398k** |
| ✅ integrate Waves | 🟢 haiku | 16:01:18 | 16:01:26 | 0m08s | 0k | 0k | 35k | 31k | **67k** |
| ✅ K10 implementer | 🔵 sonnet | 16:01:27 | 16:07:17 | 5m50s | 0k | 4k | 55k | 246k | **306k** |
| ✅ K11 implementer | 🔵 sonnet | 16:01:28 | 16:07:45 | 6m16s | 0k | 5k | 59k | 230k | **296k** |
| ✅ K15 doc-writer | 🟢 haiku | 16:01:29 | 16:02:16 | 0m47s | 0k | 8k | 65k | 592k | **666k** |
| ✅ K16 doc-writer | 🟢 haiku | 16:01:30 | 16:02:19 | 0m49s | 0k | 9k | 58k | 589k | **656k** |
| ✅ integrate Waves | 🟢 haiku | 16:07:45 | 16:07:52 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K12 implementer | 🔵 sonnet | 16:07:53 | 16:16:53 | 8m59s | 0k | 12k | 78k | 426k | **517k** |
| ✅ integrate Waves | 🟢 haiku | 16:16:53 | 16:17:00 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K13 implementer | 🔵 sonnet | 16:17:01 | 16:25:42 | 8m40s | 0k | 11k | 94k | 621k | **727k** |
| ✅ integrate Waves | 🟢 haiku | 16:25:42 | 16:26:21 | 0m39s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K14 doc-writer | 🟢 haiku | 16:26:22 | 16:27:19 | 0m57s | 0k | 11k | 74k | 799k | **885k** |
| ✅ integrate Waves | 🟢 haiku | 16:27:19 | 16:27:25 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 16:27:26 | 16:44:14 | 16m48s | 0k | 0k | 60k | 9k | **70k** |
| ✅ verifier round 1 | 🟢 haiku | 16:27:26 | 16:44:14 | 16m48s | 0k | 0k | 60k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 16:44:16 | 16:47:08 | 2m52s | 0k | 0k | 31k | 34k | **66k** |
| ✅ events T6.02 | 🟢 haiku | 16:47:08 | 16:47:17 | 0m09s | 0k | 2k | 33k | 35k | **70k** |

### 3. ticket-run · 2026-12-23 16:59:00 to 18:04:53 · ⏱️ 1h05m52s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 16:59:00 | 17:05:46 | 6m45s | 4 |
| Waves | | | not run | 0 |
| Verify | 17:05:46 | 18:00:11 | 54m24s | 7 |
| Review | 18:00:11 | 18:02:47 | 2m35s | 1 |
| Finish | 18:02:47 | 18:04:53 | 2m05s | 5 |

Tokens of this run: 0k · 59k · 842k · 3.09M · **3.99M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.02 | 🟢 haiku | 16:59:00 | 16:59:41 | 0m41s | 0k | 3k | 34k | 35k | **73k** |
| ✅ outline 1/3 T6.02 | 🟢 haiku | 16:59:43 | 17:05:46 | 6m03s | 0k | 1k | 31k | 34k | **67k** |
| ✅ outline 2/3 T6.02 | 🟢 haiku | 16:59:43 | 17:05:38 | 5m55s | 0k | 1k | 31k | 34k | **67k** |
| ✅ outline 3/3 T6.02 | 🟢 haiku | 16:59:43 | 17:05:30 | 5m47s | 0k | 1k | 31k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 17:05:46 | 17:31:29 | 25m43s | 0k | 2k | 63k | 9k | **76k** |
| ✅ verdict page 0 | 🟢 haiku | 17:31:30 | 17:31:39 | 0m09s | 0k | 2k | 36k | 34k | **73k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 17:31:40 | 17:42:10 | 10m29s | 0k | 2k | 48k | 227k | **278k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 17:31:41 | 17:42:03 | 10m22s | 0k | 2k | 47k | 129k | **179k** |
| ✅ integrate Verify | 🟢 haiku | 17:42:10 | 17:42:16 | 0m06s | 0k | 0k | 30k | 34k | **65k** |
| ✅ verifier round 2 | 🟢 haiku | 17:42:17 | 18:00:02 | 17m45s | 0k | 0k | 59k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 18:00:04 | 18:00:11 | 0m07s | 0k | 1k | 34k | 34k | **70k** |
| ✅ reviewer round 1 | 🟣 opus | 18:00:11 | 18:02:47 | 2m35s | 0k | 13k | 117k | 1.47M | **1.60M** |
| ✅ events T6.02 | 🟢 haiku | 18:02:47 | 18:02:52 | 0m04s | 0k | 0k | 31k | 34k | **67k** |
| ✅ scribe T6.02 | 🟢 haiku | 18:02:53 | 18:03:18 | 0m25s | 0k | 6k | 50k | 166k | **223k** |
| ✅ explainer T6.02 | 🔵 sonnet | 18:02:53 | 18:04:44 | 1m51s | 0k | 17k | 131k | 729k | **878k** |
| ✅ docs check T6.02 1 | 🟢 haiku | 18:04:44 | 18:04:48 | 0m03s | 0k | 0k | 30k | 34k | **65k** |
| ✅ timings T6.02 | 🟢 haiku | 18:04:49 | 18:04:53 | 0m04s | 0k | 0k | 30k | 34k | **65k** |

### 4. ticket-run · 2026-12-23 18:19:48 to 18:45:03 · ⏱️ 25m15s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 18:19:48 | 18:20:21 | 0m32s | 4 |
| Waves | | | not run | 0 |
| Verify | 18:20:21 | 18:44:39 | 24m17s | 2 |
| Review | | | not run | 0 |
| Finish | 18:44:39 | 18:45:03 | 0m24s | 5 |

Tokens of this run: 0k · 14k · 363k · 401k · **779k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.02 | 🟢 haiku | 18:19:48 | 18:20:13 | 0m25s | 0k | 3k | 35k | 36k | **75k** |
| ✅ outline 1/3 T6.02 | 🟢 haiku | 18:20:14 | 18:20:19 | 0m05s | 0k | 1k | 31k | 35k | **68k** |
| ✅ outline 2/3 T6.02 | 🟢 haiku | 18:20:14 | 18:20:21 | 0m06s | 0k | 1k | 32k | 35k | **68k** |
| ✅ outline 3/3 T6.02 | 🟢 haiku | 18:20:14 | 18:20:20 | 0m06s | 0k | 1k | 31k | 35k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 18:20:21 | 18:44:22 | 24m01s | 0k | 0k | 67k | 4k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 18:44:23 | 18:44:39 | 0m15s | 0k | 4k | 35k | 35k | **75k** |
| ✅ events T6.02 | 🟢 haiku | 18:44:39 | 18:44:46 | 0m06s | 0k | 0k | 31k | 35k | **67k** |
| ✅ docs check T6.02 1 | 🟢 haiku | 18:44:47 | 18:44:50 | 0m03s | 0k | 0k | 31k | 35k | **67k** |
| ✅ explainer T6.02 (fix links) | 🔵 sonnet | 18:44:51 | 18:44:56 | 0m04s | 0k | 0k | 31k | 40k | **72k** |
| ✅ docs check T6.02 2 | 🟢 haiku | 18:44:56 | 18:44:59 | 0m03s | 0k | 0k | 1k | 65k | **67k** |
| 🔄 integrator finish T6.02 | 🔵 sonnet | 18:44:59 | 18:45:03 | 0m03s | 0k | 0k | 32k | 42k | **75k** |
<!-- /timings -->
