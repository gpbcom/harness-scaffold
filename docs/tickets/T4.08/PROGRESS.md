# 🎫 T4.08: Project-management adapter interface, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🔌 I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [📌 REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📜 D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📌 REQ-T04-01](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [📌 REQ-T04-06](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📜 D6 Project-management tools of the first release](../../specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-11 20:45 | Plan written: 14 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 21:08 | Plan fixed: 14 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 21:08 | Plan check failed: 1 problems | ticket-plan | ⚠️ |
| 2026-12-11 21:30 | Plan written: 15 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 21:33 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-12 13:27 | Plan wording fixed: the K04 and K15 briefs no longer cite tests/contracts/pm/, approved by the person | coordinator | 🟢 check_plan_paths.py passes |
| 2026-12-12 14:25 | Integrate (Waves) | runner | ✅ 7 integrated, 0 blocked, not committed |
| 2026-12-12 14:25 | Wave 1: 7 of 7 tasks done | workers | ✅ |
| 2026-12-12 14:25 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-12 14:25 | Wave 2: 1 of 1 tasks done | workers | ✅ |
| 2026-12-12 14:25 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-12 14:25 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-12 14:25 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-12 14:25 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-12 14:25 | Wave 6: 2 of 2 tasks done | workers | ✅ |
| 2026-12-12 14:25 | Wave 7: 1 of 1 tasks done | workers | ✅ |
| 2026-12-12 14:25 | Verify 1 | verifier | ❌ 4 failures |
| 2026-12-12 14:25 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-12 14:25 | Verify 2 | verifier | ✅ passed |
| 2026-12-12 14:25 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 5 follow-ups |
| 2026-12-12 14:25 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-12 14:25 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2026-12-12 14:25 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-12 14:36 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-12 14:36 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/models/pm_adapters/exceptions/project_tool_errors.py`, `src/hscaffold/adapters/pm/README.md`, `tests/models/pm_adapters/exceptions/test_project_tool_errors.py` | `str(SEProjectToolError)` gives only the cause and the action. The adapter and the operation are stored as attributes and appear in the ERROR log line, but not in the message a person sees. Either put them in the message, or reword the pm README bullet that says the error "tells the person the tool, the operation, the cause and what to do". Owner: K10/K14. |
| `tests/contracts/pm_adapters/pm_adapter_contract.py`, `tests/contracts/pm_adapters/test_pm_adapter_contract.py` | Three checks are missing from the contract. (1) The spec's check that a token never appears in an answer, a log line or an error has no check yet; it can wait for the credential store (T4.01). (2) `unassign` is never checked to clear the assignee. (3) `check_second_claim`'s docstring says the first account is "accepted again", but it never asserts the result of the repeated assign. Owner: K04. |
| `src/hscaffold/adapters/pm/none/no_tool.py` | `list_items` returns an empty list, not the state of the roadmap files. This is acceptable while the board is out of scope (P6), but record it so the files-only board (REQ-T04-06 AC3) picks it up. Owner: K12. |
| `src/hscaffold/models/pm_adapters/board_items/board_item.py` | The Attributes entry for `column` says `(TicketState)`, but the field is `Optional[TicketState]`. Owner: K09. |
| `src/hscaffold/adapters/README.md` | The parent `adapters/` README still fails `readmes.py check` (no Overview, How it works, Mermaid or Structure). The gap was there before this ticket, but this ticket fills `adapters/pm/`, so bring the parent up to the root README's shape when convenient. Owner: K14. |
| `src/hscaffold/adapters/pm/none/README.md` | The README uses reStructuredText double backticks (``none``, ``project-management.tool``, ``NoToolAdapter``, ``INFO``) in Markdown prose. They render the same as single backticks, so this is not wrong, but single backticks would match the root README. Owner: K14. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T4.08` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-11 20:16:48 |
| 🕒 Last activity | 2026-12-12 14:54:10 |
| ⏱️ **Overall ticket time** (first start to last activity) | **18h37m22s** |
| 🤖 Time with agents working (sum of runs) | 2h35m19s |
| ⏸️ Time between runs (approvals, fixes) | 16h02m03s |
| 🔁 Workflow runs | 5 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **21.77M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 31k · 171k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 457k | 2.64M | 5.54M | **8.64M** |
| 🔵 sonnet | 0k | 126k | 986k | 4.92M | **6.03M** |
| 🟣 opus | 0k | 425k | 833k | 5.84M | **7.10M** |
| **All models** | 0k | 1.01M | 4.46M | 16.30M | **21.77M** |

### 1. ticket-plan · 2026-12-11 20:16:48 to 21:08:58 · ⏱️ 52m09s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:16:48 | 20:22:29 | 5m40s | 2 |
| Check | 20:22:29 | 20:22:53 | 0m24s | 1 |
| Plan | 20:22:54 | 20:38:31 | 15m37s | 1 |
| Write | 20:38:32 | 21:08:58 | 30m26s | 6 |

Tokens of this run: 0k · 550k · 1.29M · 3.56M · **5.40M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T4.08 | 🟢 haiku | 20:16:48 | 20:17:55 | 1m06s | 0k | 0k | 30k | 32k | **62k** |
| ✅ ticket-writer T4.08 | 🔵 sonnet | 20:17:55 | 20:22:29 | 4m33s | 0k | 7k | 66k | 331k | **405k** |
| ✅ check TICKET.md T4.08 | 🟢 haiku | 20:22:29 | 20:22:53 | 0m24s | 0k | 0k | 30k | 32k | **63k** |
| ✅ planner T4.08 | 🟣 opus | 20:22:54 | 20:38:31 | 15m37s | 0k | 130k | 162k | 1.54M | **1.83M** |
| ✅ scribe T4.08 | 🟢 haiku | 20:38:32 | 20:45:08 | 6m36s | 0k | 139k | 352k | 722k | **1.22M** |
| ✅ check PLAN.md T4.08 | 🟢 haiku | 20:45:09 | 20:45:16 | 0m07s | 0k | 1k | 31k | 33k | **66k** |
| ✅ planner fix T4.08 | 🟣 opus | 20:45:16 | 21:04:41 | 19m24s | 0k | 182k | 349k | 349k | **881k** |
| ✅ scribe fix T4.08 | 🟢 haiku | 21:04:41 | 21:08:46 | 4m05s | 0k | 86k | 205k | 458k | **749k** |
| ✅ check PLAN.md fix T4.08 | 🟢 haiku | 21:08:47 | 21:08:54 | 0m06s | 0k | 1k | 31k | 33k | **66k** |
| ✅ event plan check T4.08 | 🟢 haiku | 21:08:54 | 21:08:58 | 0m03s | 0k | 0k | 30k | 32k | **63k** |

### 2. ticket-plan · 2026-12-11 21:12:58 to 21:30:49 · ⏱️ 17m51s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 21:12:58 | 21:13:14 | 0m16s | 2 |
| Check | 21:13:15 | 21:13:18 | 0m03s | 1 |
| Plan | 21:13:19 | 21:24:54 | 11m35s | 1 |
| Write | 21:24:54 | 21:30:49 | 5m55s | 2 |

Tokens of this run: 0k · 220k · 730k · 2.92M · **3.87M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T4.08 | 🟢 haiku | 21:12:58 | 21:13:03 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ ticket-writer T4.08 | 🔵 sonnet | 21:13:04 | 21:13:14 | 0m10s | 0k | 1k | 44k | 115k | **162k** |
| ✅ check TICKET.md T4.08 | 🟢 haiku | 21:13:15 | 21:13:18 | 0m03s | 0k | 0k | 31k | 33k | **65k** |
| ✅ planner T4.08 | 🟣 opus | 21:13:19 | 21:24:54 | 11m35s | 0k | 97k | 161k | 2.13M | **2.39M** |
| ✅ scribe T4.08 | 🟢 haiku | 21:24:54 | 21:30:37 | 5m42s | 0k | 118k | 427k | 574k | **1.12M** |
| ✅ check PLAN.md T4.08 | 🟢 haiku | 21:30:37 | 21:30:49 | 0m12s | 0k | 1k | 33k | 34k | **69k** |

### 3. ticket-run · 2026-12-11 23:28:43 to 23:28:57 · ⏱️ 0m13s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 23:28:43 | 23:28:57 | 0m13s | 1 |
| Waves | | | not run | 0 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 3k · 34k · 34k · **71k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.08 | 🟢 haiku | 23:28:43 | 23:28:57 | 0m13s | 0k | 3k | 34k | 34k | **71k** |

### 4. ticket-run · 2026-12-12 13:27:38 to 14:27:23 · ⏱️ 59m44s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 13:27:38 | 13:28:07 | 0m29s | 4 |
| Waves | 13:28:07 | 13:57:57 | 29m50s | 22 |
| Verify | 13:57:58 | 14:12:59 | 15m01s | 7 |
| Review | 14:12:59 | 14:25:32 | 12m33s | 6 |
| Finish | 14:25:32 | 14:27:23 | 1m50s | 5 |

Tokens of this run: 0k · 218k · 2.03M · 9.43M · **11.69M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.08 | 🟢 haiku | 13:27:38 | 13:27:59 | 0m20s | 0k | 3k | 34k | 34k | **72k** |
| ✅ outline 1/3 T4.08 | 🟢 haiku | 13:27:59 | 13:28:05 | 0m06s | 0k | 1k | 32k | 33k | **66k** |
| ✅ outline 2/3 T4.08 | 🟢 haiku | 13:27:59 | 13:28:07 | 0m07s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 3/3 T4.08 | 🟢 haiku | 13:27:59 | 13:28:05 | 0m06s | 0k | 1k | 31k | 33k | **66k** |
| ✅ K01 test-writer | 🔵 sonnet | 13:28:07 | 13:32:58 | 4m50s | 0k | 3k | 39k | 204k | **247k** |
| ✅ K02 test-writer | 🔵 sonnet | 13:28:08 | 13:32:05 | 3m57s | 0k | 10k | 45k | 171k | **226k** |
| ✅ K03 test-writer | 🔵 sonnet | 13:28:08 | 13:29:30 | 1m22s | 0k | 9k | 50k | 164k | **223k** |
| ✅ K04 test-writer | 🔵 sonnet | 13:28:08 | 13:31:17 | 3m09s | 0k | 23k | 78k | 391k | **493k** |
| ✅ K05 test-writer | 🔵 sonnet | 13:28:08 | 13:32:04 | 3m56s | 0k | 7k | 52k | 292k | **352k** |
| ✅ K06 test-writer | 🔵 sonnet | 13:28:08 | 13:32:06 | 3m57s | 0k | 4k | 46k | 180k | **231k** |
| ✅ K07 test-writer | 🔵 sonnet | 13:28:08 | 13:32:03 | 3m55s | 0k | 4k | 43k | 267k | **316k** |
| ✅ integrate Waves | 🟢 haiku | 13:32:58 | 13:33:05 | 0m07s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K08 implementer | 🔵 sonnet | 13:33:06 | 13:34:11 | 1m05s | 0k | 3k | 42k | 205k | **251k** |
| ✅ integrate Waves | 🟢 haiku | 13:34:11 | 13:36:38 | 2m26s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K09 implementer | 🔵 sonnet | 13:36:39 | 13:39:09 | 2m30s | 0k | 9k | 63k | 749k | **821k** |
| ✅ K10 implementer | 🔵 sonnet | 13:36:39 | 13:38:36 | 1m57s | 0k | 8k | 53k | 453k | **515k** |
| ✅ integrate Waves | 🟢 haiku | 13:39:33 | 13:43:15 | 3m42s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K11 implementer | 🔵 sonnet | 13:43:16 | 13:44:38 | 1m22s | 0k | 7k | 49k | 281k | **338k** |
| ✅ integrate Waves | 🟢 haiku | 13:45:07 | 13:47:38 | 2m30s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K12 implementer | 🔵 sonnet | 13:47:38 | 13:48:51 | 1m12s | 0k | 5k | 45k | 221k | **273k** |
| ✅ integrate Waves | 🟢 haiku | 13:49:18 | 13:51:57 | 2m38s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K13 implementer | 🔵 sonnet | 13:51:57 | 13:52:32 | 0m34s | 0k | 2k | 42k | 220k | **264k** |
| ✅ K15 doc-writer | 🟢 haiku | 13:51:57 | 13:53:20 | 1m23s | 0k | 17k | 69k | 867k | **953k** |
| ✅ integrate Waves | 🟢 haiku | 13:53:21 | 13:55:15 | 1m54s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K14 doc-writer | 🟢 haiku | 13:55:15 | 13:57:06 | 1m51s | 0k | 23k | 83k | 1.15M | **1.26M** |
| ✅ integrate Waves | 🟢 haiku | 13:57:07 | 13:57:57 | 0m50s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier round 1 | 🟢 haiku | 13:57:58 | 14:05:00 | 7m02s | 0k | 2k | 65k | 42k | **111k** |
| ✅ verdict page 0 | 🟢 haiku | 14:05:00 | 14:05:25 | 0m25s | 0k | 8k | 38k | 33k | **80k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 14:05:26 | 14:05:41 | 0m15s | 0k | 1k | 33k | 116k | **150k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 14:05:26 | 14:05:40 | 0m13s | 0k | 1k | 34k | 80k | **116k** |
| ✅ integrate Verify | 🟢 haiku | 14:05:42 | 14:05:47 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier round 2 | 🟢 haiku | 14:05:47 | 14:12:41 | 6m53s | 0k | 0k | 63k | 42k | **106k** |
| ✅ verdict page 0 | 🟢 haiku | 14:12:42 | 14:12:59 | 0m17s | 0k | 5k | 36k | 33k | **75k** |
| ✅ reviewer round 1 | 🟣 opus | 14:12:59 | 14:14:59 | 2m00s | 0k | 12k | 111k | 1.75M | **1.87M** |
| ✅ K14 doc-writer (fix) | 🟢 haiku | 14:14:59 | 14:15:21 | 0m21s | 0k | 3k | 54k | 274k | **331k** |
| ✅ integrate Review | 🟢 haiku | 14:15:21 | 14:17:36 | 2m14s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier after review 1 | 🟢 haiku | 14:17:36 | 14:24:57 | 7m20s | 0k | 0k | 68k | 37k | **106k** |
| ✅ verdict page 0 | 🟢 haiku | 14:24:58 | 14:25:15 | 0m17s | 0k | 5k | 35k | 33k | **74k** |
| ✅ reviewer round 2 | 🟣 opus | 14:25:15 | 14:25:32 | 0m16s | 0k | 1k | 47k | 78k | **127k** |
| ✅ events T4.08 | 🟢 haiku | 14:25:32 | 14:25:54 | 0m22s | 0k | 2k | 33k | 33k | **69k** |
| ✅ scribe T4.08 | 🟢 haiku | 14:25:55 | 14:26:18 | 0m23s | 0k | 4k | 49k | 190k | **244k** |
| ✅ explainer T4.08 | 🔵 sonnet | 14:25:55 | 14:27:14 | 1m18s | 0k | 12k | 75k | 363k | **450k** |
| ✅ docs check T4.08 1 | 🟢 haiku | 14:27:14 | 14:27:17 | 0m03s | 0k | 0k | 31k | 33k | **64k** |
| ✅ timings T4.08 | 🟢 haiku | 14:27:18 | 14:27:23 | 0m04s | 0k | 0k | 31k | 33k | **64k** |

### 5. ticket-run · 2026-12-12 14:28:51 to 14:54:10 · ⏱️ 25m19s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:28:51 | 14:29:19 | 0m27s | 4 |
| Waves | | | not run | 0 |
| Verify | 14:29:19 | 14:36:48 | 7m29s | 2 |
| Review | | | not run | 0 |
| Finish | 14:36:49 | 14:54:10 | 17m21s | 3 |

Tokens of this run: 0k · 16k · 368k · 355k · **739k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.08 | 🟢 haiku | 14:28:51 | 14:29:11 | 0m20s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T4.08 | 🟢 haiku | 14:29:11 | 14:29:18 | 0m06s | 0k | 1k | 32k | 33k | **66k** |
| ✅ outline 2/3 T4.08 | 🟢 haiku | 14:29:11 | 14:29:19 | 0m07s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 3/3 T4.08 | 🟢 haiku | 14:29:11 | 14:29:18 | 0m06s | 0k | 1k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 14:29:19 | 14:36:30 | 7m10s | 0k | 0k | 59k | 9k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 14:36:30 | 14:36:48 | 0m18s | 0k | 5k | 36k | 33k | **75k** |
| ✅ events T4.08 | 🟢 haiku | 14:36:49 | 14:36:53 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T4.08 1 | 🟢 haiku | 14:36:53 | 14:36:57 | 0m03s | 0k | 0k | 31k | 33k | **65k** |
| ✅ integrator finish T4.08 | 🔵 sonnet | 14:36:57 | 14:54:10 | 17m13s | 0k | 0k | 77k | 109k | **188k** |
<!-- /timings -->
