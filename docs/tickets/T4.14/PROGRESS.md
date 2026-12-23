# 🎫 T4.14: Notion adapter, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T04-10](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md)
- [🔌 I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [📌 REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📌 REQ-T04-01 One interface for every project-management tool](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [📌 REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [📝 UC-F6-01 Create the board from the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📜 D6 Project-management tools of the first release](../../specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)
- [📜 D44 A verified assignee before a ticket is planned or run](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [⚙️ T4 Project-management adapters](../../specs/03-technical/t04-project-management-adapters/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-14 11:50 | Plan written: 12 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-14 11:54 | Plan fixed: 12 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-14 12:19 | Dropped K01 and K06 (enums, credential, config tests) and the parent pm conftest from K05, now on develop through the groundwork PR #311; K11 and K12 trimmed to what the adapter adds. | coordinator | 🟢 check_plan.py and check_plan_paths.py pass |
| 2026-12-14 12:55 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-16 12:01 | Integrate (Waves) | integrator | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-16 12:01 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-16 12:01 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-16 12:01 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-16 12:01 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-16 12:01 | Wave 5: 2 of 2 tasks done | workers | ✅ |
| 2026-12-16 12:01 | Verify 1 | verifier | ❌ 4 failures |
| 2026-12-16 12:01 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-16 12:01 | Verify 2 | verifier | ✅ passed |
| 2026-12-16 12:01 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 8 follow-ups |
| 2026-12-16 12:01 | Integrate (Review) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-16 12:01 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 4 follow-ups |
| 2026-12-16 12:01 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-16 12:20 | Code reviewed, push approved | 👤 person | 🟢 |
| 2026-12-16 12:36 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-16 12:36 | Verify 1 (1 not applicable) | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T4.14` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-14 11:14:27 |
| 🕒 Last activity | 2026-12-16 12:37:23 |
| ⏱️ **Overall ticket time** (first start to last activity) | **49h22m55s** |
| 🤖 Time with agents working (sum of runs) | 2h55m55s |
| ⏸️ Time between runs (approvals, fixes) | 46h27m00s |
| 🔁 Workflow runs | 5 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **18.48M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 31k · 70k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 91k | 1.71M | 3.68M | **5.48M** |
| 🔵 sonnet | 0k | 136k | 896k | 7.52M | **8.56M** |
| 🟣 opus | 0k | 156k | 490k | 3.80M | **4.45M** |
| **All models** | 0k | 383k | 3.09M | 15.00M | **18.48M** |

### 1. ticket-plan · 2026-12-14 11:14:27 to 11:15:25 · ⏱️ 0m58s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 11:14:27 | 11:15:25 | 0m58s | 1 |
| Check | | | not run | 0 |
| Plan | | | not run | 0 |
| Write | | | not run | 0 |

Tokens of this run: 0k · 0k · 0k · 0k · **0k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔄 done check T4.14 | 🟢 haiku | 11:14:27 | 11:15:25 | 0m58s | 0k | 0k | 0k | 0k | **0k** |

### 2. ticket-plan · 2026-12-14 11:18:20 to 11:54:47 · ⏱️ 36m27s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 11:18:20 | 11:24:56 | 6m35s | 3 |
| Check | 11:24:56 | 11:37:54 | 12m57s | 2 |
| Plan | 11:37:54 | 11:49:56 | 12m01s | 1 |
| Write | 11:49:57 | 11:54:47 | 4m50s | 5 |

Tokens of this run: 0k · 142k · 465k · 3.04M · **3.65M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T4.14 | 🟢 haiku | 11:18:20 | 11:18:25 | 0m05s | 0k | 0k | 30k | 33k | **64k** |
| ✅ claim T4.14 | 🟢 haiku | 11:18:26 | 11:19:28 | 1m01s | 0k | 0k | 30k | 33k | **64k** |
| ✅ ticket-writer T4.14 | 🔵 sonnet | 11:19:34 | 11:24:56 | 5m21s | 0k | 7k | 58k | 188k | **254k** |
| ✅ check TICKET.md T4.14 | 🟢 haiku | 11:24:56 | 11:34:56 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ check TICKET.md T4.14 | 🟢 haiku | 11:34:56 | 11:37:54 | 2m57s | 0k | 0k | 31k | 33k | **64k** |
| ✅ planner T4.14 | 🟣 opus | 11:37:54 | 11:49:56 | 12m01s | 0k | 89k | 143k | 2.44M | **2.67M** |
| ✅ plan.py write T4.14 | 🟢 haiku | 11:49:57 | 11:50:00 | 0m03s | 0k | 0k | 30k | 32k | **64k** |
| ✅ check PLAN.md T4.14 | 🟢 haiku | 11:50:01 | 11:50:08 | 0m06s | 0k | 1k | 32k | 33k | **67k** |
| ✅ planner fix T4.14 | 🟣 opus | 11:50:08 | 11:54:31 | 4m22s | 0k | 41k | 71k | 152k | **264k** |
| ✅ plan.py write fix T4.14 | 🟢 haiku | 11:54:31 | 11:54:34 | 0m03s | 0k | 0k | 3k | 60k | **64k** |
| ✅ check PLAN.md fix T4.14 | 🟢 haiku | 11:54:35 | 11:54:47 | 0m12s | 0k | 1k | 32k | 33k | **67k** |

### 3. ticket-run · 2026-12-15 15:46:09 to 16:10:51 · ⏱️ 24m42s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:46:09 | 15:52:00 | 5m51s | 4 |
| Waves | 15:52:01 | 16:10:51 | 18m50s | 7 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 75k · 495k · 3.79M · **4.36M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.14 | 🟢 haiku | 15:46:09 | 15:46:52 | 0m43s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T4.14 | 🟢 haiku | 15:46:52 | 15:51:17 | 4m24s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 2/3 T4.14 | 🟢 haiku | 15:46:52 | 15:50:05 | 3m12s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 3/3 T4.14 | 🟢 haiku | 15:46:52 | 15:52:00 | 5m07s | 0k | 1k | 31k | 33k | **66k** |
| ✅ K02 test-writer | 🔵 sonnet | 15:52:01 | 15:54:19 | 2m18s | 0k | 12k | 49k | 473k | **535k** |
| ✅ K03 test-writer | 🔵 sonnet | 15:52:01 | 15:54:27 | 2m26s | 0k | 11k | 52k | 382k | **447k** |
| ✅ K04 test-writer | 🔵 sonnet | 15:52:02 | 15:53:31 | 1m29s | 0k | 7k | 45k | 357k | **411k** |
| ✅ K05 test-writer | 🔵 sonnet | 15:52:02 | 15:55:45 | 3m43s | 0k | 17k | 77k | 967k | **1.06M** |
| ✅ integrate Waves | 🟢 haiku | 15:55:47 | 15:55:58 | 0m11s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K08 implementer | 🔵 sonnet | 15:55:59 | 16:05:26 | 9m27s | 0k | 18k | 74k | 1.34M | **1.43M** |
| 🔄 integrate Waves | 🟢 haiku | 16:08:31 | 16:10:51 | 2m19s | 0k | 1k | 32k | 103k | **137k** |

### 4. ticket-run · 2026-12-16 10:22:00 to 12:03:07 · ⏱️ 1h41m07s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 10:22:00 | 10:24:30 | 2m29s | 4 |
| Waves | 10:24:31 | 10:58:51 | 34m20s | 9 |
| Verify | 10:58:51 | 11:33:42 | 34m50s | 7 |
| Review | 11:33:42 | 12:01:19 | 27m36s | 7 |
| Finish | 12:01:19 | 12:03:07 | 1m48s | 5 |

Tokens of this run: 0k · 154k · 1.78M · 7.80M · **9.73M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.14 | 🟢 haiku | 10:22:00 | 10:22:28 | 0m27s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T4.14 | 🟢 haiku | 10:22:28 | 10:24:30 | 2m01s | 0k | 0k | 32k | 33k | **66k** |
| ✅ outline 2/3 T4.14 | 🟢 haiku | 10:22:28 | 10:24:09 | 1m40s | 0k | 1k | 32k | 33k | **66k** |
| ✅ outline 3/3 T4.14 | 🟢 haiku | 10:22:28 | 10:24:08 | 1m40s | 0k | 1k | 32k | 33k | **67k** |
| ✅ K07 implementer | 🔵 sonnet | 10:24:31 | 10:28:10 | 3m39s | 0k | 9k | 55k | 512k | **577k** |
| ✅ K11 doc-writer | 🟢 haiku | 10:24:31 | 10:26:06 | 1m35s | 0k | 7k | 57k | 384k | **448k** |
| ✅ integrate Waves | 🟢 haiku | 10:30:12 | 10:30:18 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ integrator Waves | 🔵 sonnet | 10:30:18 | 10:42:36 | 12m17s | 0k | 1k | 83k | 155k | **239k** |
| ✅ K09 implementer | 🔵 sonnet | 10:42:37 | 10:49:34 | 6m56s | 0k | 27k | 112k | 1.93M | **2.07M** |
| ✅ integrate Waves | 🟢 haiku | 10:51:24 | 10:57:19 | 5m55s | 0k | 0k | 60k | 5k | **66k** |
| ✅ K10 doc-writer | 🟢 haiku | 10:57:20 | 10:58:44 | 1m24s | 0k | 15k | 75k | 754k | **845k** |
| ✅ K12 doc-writer | 🟢 haiku | 10:57:20 | 10:58:23 | 1m03s | 0k | 7k | 55k | 487k | **551k** |
| ✅ integrate Waves | 🟢 haiku | 10:58:45 | 10:58:51 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 10:58:51 | 11:13:52 | 15m01s | 0k | 1k | 69k | 4k | **75k** |
| ✅ verdict page 0 | 🟢 haiku | 11:13:53 | 11:14:16 | 0m23s | 0k | 6k | 36k | 33k | **77k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 11:14:17 | 11:22:18 | 8m01s | 0k | 2k | 43k | 261k | **306k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 11:14:17 | 11:24:17 | 9m59s | 0k | 1k | 38k | 119k | **159k** |
| ✅ integrate Verify | 🟢 haiku | 11:24:17 | 11:24:23 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 2 | 🟢 haiku | 11:24:24 | 11:33:31 | 9m07s | 0k | 0k | 64k | 4k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 11:33:32 | 11:33:42 | 0m10s | 0k | 2k | 33k | 33k | **69k** |
| ✅ reviewer round 1 | 🟣 opus | 11:33:42 | 11:36:45 | 3m03s | 0k | 17k | 186k | 908k | **1.11M** |
| ✅ FIX-K07+K09+K04+K05 implementer (fix) | 🔵 sonnet | 11:36:46 | 11:38:38 | 1m51s | 0k | 4k | 58k | 400k | **463k** |
| ✅ K10 doc-writer (fix) | 🟢 haiku | 11:36:46 | 11:37:42 | 0m55s | 0k | 6k | 54k | 622k | **684k** |
| ✅ integrate Review | 🟢 haiku | 11:40:46 | 11:47:13 | 6m27s | 0k | 0k | 60k | 5k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 11:47:13 | 11:59:59 | 12m46s | 0k | 0k | 60k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 12:00:00 | 12:00:11 | 0m10s | 0k | 2k | 33k | 33k | **68k** |
| ✅ reviewer round 2 | 🟣 opus | 12:00:11 | 12:01:19 | 1m07s | 0k | 7k | 89k | 303k | **400k** |
| ✅ events T4.14 | 🟢 haiku | 12:01:19 | 12:01:27 | 0m07s | 0k | 1k | 32k | 33k | **68k** |
| ✅ scribe T4.14 | 🟢 haiku | 12:01:27 | 12:01:53 | 0m26s | 0k | 6k | 48k | 121k | **176k** |
| ✅ explainer T4.14 | 🔵 sonnet | 12:01:27 | 12:02:55 | 1m27s | 0k | 13k | 78k | 361k | **453k** |
| ✅ docs check T4.14 1 | 🟢 haiku | 12:02:55 | 12:03:02 | 0m07s | 0k | 0k | 31k | 33k | **64k** |
| ✅ timings T4.14 | 🟢 haiku | 12:03:02 | 12:03:07 | 0m05s | 0k | 0k | 31k | 33k | **65k** |

### 5. ticket-run · 2026-12-16 12:24:42 to 12:37:23 · ⏱️ 12m40s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:24:42 | 12:25:15 | 0m32s | 4 |
| Waves | | | not run | 0 |
| Verify | 12:25:15 | 12:36:30 | 11m14s | 2 |
| Review | | | not run | 0 |
| Finish | 12:36:30 | 12:37:23 | 0m52s | 5 |

Tokens of this run: 0k · 10k · 355k · 376k · **743k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.14 | 🟢 haiku | 12:24:42 | 12:25:07 | 0m25s | 0k | 3k | 34k | 34k | **72k** |
| ✅ outline 1/3 T4.14 | 🟢 haiku | 12:25:08 | 12:25:15 | 0m06s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 2/3 T4.14 | 🟢 haiku | 12:25:08 | 12:25:15 | 0m07s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 3/3 T4.14 | 🟢 haiku | 12:25:08 | 12:25:14 | 0m06s | 0k | 1k | 31k | 33k | **65k** |
| ✅ verifier round 1 | 🟢 haiku | 12:25:15 | 12:36:19 | 11m03s | 0k | 0k | 59k | 9k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 12:36:20 | 12:36:30 | 0m10s | 0k | 2k | 32k | 33k | **68k** |
| ✅ events T4.14 | 🟢 haiku | 12:36:30 | 12:36:36 | 0m06s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T4.14 1 | 🟢 haiku | 12:36:37 | 12:36:42 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ explainer T4.14 (fix links) | 🔵 sonnet | 12:36:42 | 12:36:50 | 0m07s | 0k | 0k | 36k | 33k | **70k** |
| ✅ docs check T4.14 2 | 🟢 haiku | 12:36:50 | 12:36:55 | 0m05s | 0k | 0k | 3k | 60k | **64k** |
| ✅ integrator finish T4.14 | 🔵 sonnet | 12:36:56 | 12:37:23 | 0m26s | 0k | 0k | 31k | 38k | **70k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/adapter/pm/notion/notion.py src/hscaffold/adapter/pm/notion/README.md tests/contract/pm/notion/server/handler.py tests/contract/pm/notion/test_board.py | update_item drops the new body silently: no Degradation, no log line, nothing in the README. UC-F6-01 3a updates every item whose title or body differs. The approved plan records this as an assumption, so it does not hold the merge, but it contradicts the use case. Replace the page's blocks, or at least log it at WARNING and document it, before P6 builds board refresh. |
| src/hscaffold/adapter/pm/notion/client/client.py tests/adapter/pm/notion/client/test_client.py tests/contract/pm/notion/server/handler.py tests/contract/pm/notion/server/server.py | A 403 (restricted_resource) means a capability is missing, not a bad token. Quote Notion's message and name the capabilities to grant, beside the credential's name. No test covers a 403 today. |
| src/hscaffold/adapter/pm/notion/notion.py tests/contract/pm/notion/test_failures.py | Every refusal of the PATCH becomes a forbidden transition, a 409 conflict included. The error gives the current status as 'unknown' when it maps to no state, although the page holds its real name. The 'allowed statuses' include the target just refused. Read the status name from the page, leave the target out of the list, and convert only a 400 validation error. |
| src/hscaffold/adapter/pm/notion/notion.py tests/contract/pm/notion/test_board.py | find_account returns the first person whose name, email or email local part equals the handle. Two people sharing a display name or a local part give a silent wrong assignment. Prefer an exact email, and report an ambiguous handle instead of picking the first. |
| src/hscaffold/adapter/pm/notion/notion.py tests/contract/pm/notion/test_board.py tests/contract/pm/notion/server/handler.py | As I know the Notion API, a page read returns at most 25 entries of a relation. link rewrites the relation from that read, so an item with more than 25 prerequisites would lose the rest. The largest in this roadmap is 20 (T9.08). Page through the property when has_more is true. Also, a second parent link is appended rather than replacing the first, and reads keep returning the old parent. |
| src/hscaffold/adapter/pm/notion/notion.py src/hscaffold/adapter/pm/notion/client/client.py tests/contract/pm/notion/test_board.py | A POST /v1/pages is sent again after a 5xx. If Notion had created the page before answering, the retry makes a duplicate. Query the title again before retrying a creation. A body of more than 100 paragraphs is also likely to be refused, as Notion limits the children of one request: send the rest in later calls. |
| src/hscaffold/adapter/pm/notion/notion.py | The link degradation tells a person to 'call add_relation_properties once you confirm', which is a Python method name. Name only what the person can do: add the Parent or Blocked by relation property in Notion. |
| tests/adapter/pm/notion/client/test_client.py tests/contract/README.md src/hscaffold/adapter/pm/notion/README.md | test_post_sends_the_json_body and test_patch_sends_the_json_body never check the body, and test_a_404_is_refused_and_quotes_notions_message checks only '404'. tests/contract/README.md places the missing-relation tests in test_failures.py while they are in test_board.py, and its tree draws notion/ after a closing branch. The Notion README promises a list of its Proposed items that it does not give. |
| src/hscaffold/adapter/pm/notion/client/client.py tests/adapter/pm/notion/client/test_client.py | The store strips only the ends of a token. If a pasted token holds a line break in its middle, http.client raises ValueError('Invalid header value ...'), whose text quotes the Authorization header, token included. _send does not catch ValueError, so the adapter lets it out as a raw error. Found by reading the code, not run. Refuse a token with a control or non-ASCII character in _token, raising SEProjectToolUnauthorizedError without quoting the value and without chaining the cause, and add a test. Check whether the other HTTP clients need the same, as the better place may be CredentialToken. |
| src/hscaffold/adapter/pm/notion/README.md | 'today hscaffold doctor checks the Git host only' is too narrow: doctor also checks the overrides, the drift and the AI tool adapters. Say that, of the Git host and the project-management tool, it checks only the Git host today. |
| src/hscaffold/adapter/pm/notion/README.md | The table has no row for SEProjectToolUnreachableError (no network, a truncated answer, a body that is not JSON, a 5xx after the retries). Add it, with 'check the network and the status of Notion' as the action. |
| tests/adapter/pm/notion/client/test_client.py | The server thread is not a daemon and its accept() has no timeout, so a client that fails before it connects could leave the thread waiting and hold the pytest process. Set a timeout on the listener or make the thread a daemon. |
