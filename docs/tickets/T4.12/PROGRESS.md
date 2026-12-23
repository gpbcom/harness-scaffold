# 🎫 T4.12: Linear adapter, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T04-08](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md)
- [🔌 I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md#errors)
- [🔌 I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md#tests)
- [📌 REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📌 REQ-T04-05 Columns mapped in harness.yaml](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [📌 REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [📝 UC-F6-01 Create the board from the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📝 UC-F6-02 Move a card as its ticket progresses](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [⚙️ T4 Project-management adapters](../../specs/03-technical/t04-project-management-adapters/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-14 11:39 | Plan written: 16 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-14 11:47 | Plan fixed: 16 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-14 12:20 | Dropped the model enum and config tasks (K01, K11), the model/config README, and the parent tests/contract/pm/conftest.py change (the recorded_tools fixture moved to tests/contract/pm/linear/conftest.py, built through RecordedTools): already on develop through AdapterSuite and the enums, groundwork #311 | coordinator | 🟢 check_plan.py and check_plan_paths.py pass |
| 2026-12-14 12:55 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-16 11:36 | Fixer added tests/contract/pm/linear/fake/graphql_selection.py to K02 | test-writer | ➕ added |
| 2026-12-16 11:53 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-16 11:53 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-16 11:53 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-16 11:53 | Integrate (Waves) | integrator | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-16 11:53 | Wave 5: 2 of 2 tasks done | workers | ✅ |
| 2026-12-16 11:53 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-16 11:53 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-16 11:53 | Verify 2 | verifier | ✅ passed |
| 2026-12-16 11:53 | Review 1 (full) | reviewer | ⚠️ 4 blocking, 7 follow-ups |
| 2026-12-16 11:53 | Integrate (Review) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-16 11:53 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 6 follow-ups |
| 2026-12-16 11:53 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-16 12:04 | Code reviewed, push approved | 👤 person | 🟢 |
| 2026-12-16 12:30 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-16 12:30 | Verify 1 (1 not applicable) | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T4.12` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-14 11:14:27 |
| 🕒 Last activity | 2026-12-16 12:31:57 |
| ⏱️ **Overall ticket time** (first start to last activity) | **49h17m30s** |
| 🤖 Time with agents working (sum of runs) | 2h52m02s |
| ⏸️ Time between runs (approvals, fixes) | 46h25m27s |
| 🔁 Workflow runs | 6 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **21.44M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 31k · 96k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 98k | 1.92M | 3.84M | **5.86M** |
| 🔵 sonnet | 0k | 161k | 1.21M | 9.37M | **10.74M** |
| 🟣 opus | 0k | 217k | 551k | 4.07M | **4.84M** |
| **All models** | 0k | 478k | 3.68M | 17.28M | **21.44M** |

### 1. ticket-plan · 2026-12-14 11:14:27 to 11:15:25 · ⏱️ 0m57s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 11:14:27 | 11:15:25 | 0m57s | 1 |
| Check | | | not run | 0 |
| Plan | | | not run | 0 |
| Write | | | not run | 0 |

Tokens of this run: 0k · 0k · 0k · 0k · **0k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔄 done check T4.12 | 🟢 haiku | 11:14:27 | 11:15:25 | 0m57s | 0k | 0k | 0k | 0k | **0k** |

### 2. ticket-plan · 2026-12-14 11:18:20 to 11:47:20 · ⏱️ 29m00s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 11:18:20 | 11:22:00 | 3m39s | 3 |
| Check | 11:22:00 | 11:24:26 | 2m26s | 1 |
| Plan | 11:24:27 | 11:39:34 | 15m06s | 1 |
| Write | 11:39:34 | 11:47:20 | 7m46s | 5 |

Tokens of this run: 0k · 200k · 533k · 3.32M · **4.05M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T4.12 | 🟢 haiku | 11:18:20 | 11:19:25 | 1m05s | 0k | 0k | 30k | 33k | **64k** |
| ✅ claim T4.12 | 🟢 haiku | 11:19:26 | 11:20:28 | 1m01s | 0k | 0k | 30k | 33k | **64k** |
| ✅ ticket-writer T4.12 | 🔵 sonnet | 11:20:29 | 11:22:00 | 1m30s | 0k | 7k | 67k | 259k | **334k** |
| ✅ check TICKET.md T4.12 | 🟢 haiku | 11:22:00 | 11:24:26 | 2m26s | 0k | 0k | 31k | 32k | **64k** |
| ✅ planner T4.12 | 🟣 opus | 11:24:27 | 11:39:34 | 15m06s | 0k | 120k | 146k | 2.41M | **2.68M** |
| ✅ plan.py write T4.12 | 🟢 haiku | 11:39:34 | 11:39:37 | 0m03s | 0k | 0k | 30k | 32k | **64k** |
| ✅ check PLAN.md T4.12 | 🟢 haiku | 11:39:37 | 11:39:45 | 0m07s | 0k | 1k | 32k | 33k | **67k** |
| ✅ planner fix T4.12 | 🟣 opus | 11:39:46 | 11:47:05 | 7m19s | 0k | 68k | 100k | 418k | **587k** |
| ✅ plan.py write fix T4.12 | 🟢 haiku | 11:47:05 | 11:47:09 | 0m03s | 0k | 0k | 30k | 32k | **64k** |
| ✅ check PLAN.md fix T4.12 | 🟢 haiku | 11:47:09 | 11:47:20 | 0m10s | 0k | 1k | 32k | 33k | **67k** |

### 3. ticket-run · 2026-12-15 15:46:09 to 16:22:20 · ⏱️ 36m10s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:46:09 | 15:47:22 | 1m12s | 4 |
| Waves | 15:47:22 | 16:22:20 | 34m57s | 20 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 89k · 866k · 4.81M · **5.76M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.12 | 🟢 haiku | 15:46:09 | 15:46:57 | 0m48s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T4.12 | 🟢 haiku | 15:46:57 | 15:47:19 | 0m21s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 2/3 T4.12 | 🟢 haiku | 15:46:57 | 15:47:21 | 0m24s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 3/3 T4.12 | 🟢 haiku | 15:46:57 | 15:47:22 | 0m24s | 0k | 1k | 32k | 33k | **66k** |
| ✅ K02 test-writer | 🔵 sonnet | 15:47:22 | 15:53:36 | 6m13s | 0k | 11k | 50k | 280k | **342k** |
| ✅ K03 test-writer | 🔵 sonnet | 15:47:23 | 15:48:38 | 1m15s | 0k | 3k | 41k | 168k | **213k** |
| ✅ K04 test-writer | 🔵 sonnet | 15:47:23 | 15:49:03 | 1m39s | 0k | 4k | 42k | 254k | **301k** |
| ✅ K05 test-writer | 🔵 sonnet | 15:47:23 | 15:49:12 | 1m48s | 0k | 5k | 43k | 216k | **266k** |
| ✅ K06 test-writer | 🔵 sonnet | 15:47:24 | 15:49:05 | 1m41s | 0k | 3k | 44k | 227k | **275k** |
| ✅ K07 test-writer | 🔵 sonnet | 15:47:24 | 15:51:49 | 4m24s | 0k | 8k | 52k | 341k | **403k** |
| ✅ K08 test-writer | 🔵 sonnet | 15:47:24 | 15:52:11 | 4m46s | 0k | 7k | 52k | 344k | **403k** |
| ✅ K09 test-writer | 🔵 sonnet | 15:47:25 | 15:48:55 | 1m30s | 0k | 5k | 58k | 471k | **535k** |
| ✅ K10 test-writer | 🔵 sonnet | 15:48:38 | 15:51:57 | 3m19s | 0k | 7k | 55k | 499k | **561k** |
| ✅ integrate Waves | 🟢 haiku | 15:53:37 | 15:54:00 | 0m22s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K13 implementer | 🔵 sonnet | 15:54:01 | 15:56:40 | 2m38s | 0k | 5k | 46k | 314k | **366k** |
| ✅ integrate Waves | 🟢 haiku | 16:00:16 | 16:06:32 | 6m15s | 0k | 1k | 33k | 103k | **139k** |
| ❌ K12 implementer | 🔵 sonnet | 16:06:33 | 16:10:05 | 3m32s | 0k | 16k | 69k | 1.13M | **1.22M** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 16:13:45 | 16:14:19 | 0m34s | 0k | 0k | 32k | 77k | **110k** |
| ✅ integrate Waves | 🟢 haiku | 16:14:19 | 16:14:47 | 0m27s | 0k | 0k | 31k | 33k | **65k** |
| 🔄 K12 implementer | 🔵 sonnet | 16:14:47 | 16:20:18 | 5m30s | 0k | 0k | 50k | 170k | **221k** |
| 🔄 K12 implementer (retry) | 🔵 sonnet | 16:20:18 | 16:20:19 | 0m00s | 0k | 0k | 0k | 0k | **0k** |
| 🔄 events T4.12 | 🟢 haiku | 16:20:20 | 16:21:16 | 0m56s | 0k | 0k | 0k | 0k | **0k** |
| 🔄 events T4.12 | 🟢 haiku | 16:21:16 | 16:21:17 | 0m00s | 0k | 0k | 0k | 0k | **0k** |
| 🔄 scribe events T4.12 | 🟢 haiku | 16:21:21 | 16:22:20 | 0m58s | 0k | 0k | 0k | 0k | **0k** |

### 4. ticket-run · 2026-12-16 10:22:00 to 11:55:15 · ⏱️ 1h33m14s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 10:22:00 | 10:24:09 | 2m08s | 4 |
| Waves | 10:24:09 | 10:55:56 | 31m46s | 8 |
| Verify | 10:55:56 | 11:22:29 | 26m32s | 7 |
| Review | 11:22:29 | 11:53:50 | 31m20s | 7 |
| Finish | 11:53:50 | 11:55:15 | 1m25s | 5 |

Tokens of this run: 0k · 169k · 1.79M · 8.59M · **10.55M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.12 | 🟢 haiku | 10:22:00 | 10:22:28 | 0m27s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T4.12 | 🟢 haiku | 10:22:28 | 10:24:08 | 1m40s | 0k | 0k | 32k | 33k | **66k** |
| ✅ outline 2/3 T4.12 | 🟢 haiku | 10:22:28 | 10:23:30 | 1m02s | 0k | 0k | 32k | 33k | **66k** |
| ✅ outline 3/3 T4.12 | 🟢 haiku | 10:22:28 | 10:24:09 | 1m40s | 0k | 1k | 32k | 33k | **67k** |
| ✅ K12 implementer | 🔵 sonnet | 10:24:09 | 10:28:16 | 4m07s | 0k | 10k | 64k | 578k | **653k** |
| ✅ integrate Waves | 🟢 haiku | 10:30:24 | 10:38:06 | 7m41s | 0k | 0k | 60k | 5k | **66k** |
| ✅ K14 implementer | 🔵 sonnet | 10:38:06 | 10:45:58 | 7m51s | 0k | 24k | 102k | 2.06M | **2.19M** |
| ✅ integrate Waves | 🟢 haiku | 10:48:06 | 10:53:54 | 5m48s | 0k | 0k | 60k | 5k | **66k** |
| ✅ K15 doc-writer | 🟢 haiku | 10:53:55 | 10:54:58 | 1m03s | 0k | 10k | 57k | 519k | **587k** |
| ✅ K16 doc-writer | 🟢 haiku | 10:53:56 | 10:55:22 | 1m26s | 0k | 12k | 69k | 790k | **873k** |
| ✅ integrate Waves | 🟢 haiku | 10:55:23 | 10:55:28 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ integrator Waves | 🔵 sonnet | 10:55:29 | 10:55:56 | 0m26s | 0k | 1k | 41k | 233k | **276k** |
| ✅ verifier round 1 | 🟢 haiku | 10:55:56 | 11:04:23 | 8m27s | 0k | 2k | 61k | 9k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 11:04:24 | 11:04:39 | 0m15s | 0k | 4k | 35k | 33k | **73k** |
| ✅ K09 test-writer (fix) | 🔵 sonnet | 11:04:40 | 11:13:48 | 9m08s | 0k | 1k | 34k | 158k | **195k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 11:04:40 | 11:13:50 | 9m10s | 0k | 1k | 37k | 163k | **201k** |
| ✅ integrate Verify | 🟢 haiku | 11:13:50 | 11:13:56 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 2 | 🟢 haiku | 11:13:57 | 11:22:18 | 8m21s | 0k | 0k | 60k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 11:22:19 | 11:22:29 | 0m10s | 0k | 2k | 33k | 33k | **70k** |
| ✅ reviewer round 1 | 🟣 opus | 11:22:29 | 11:25:03 | 2m34s | 0k | 16k | 169k | 609k | **795k** |
| ✅ FIX-K12+K02+K07+K05+K14+K09 implementer (fix) | 🔵 sonnet | 11:25:04 | 11:35:34 | 10m30s | 0k | 21k | 87k | 1.08M | **1.19M** |
| ✅ K15 doc-writer (fix) | 🟢 haiku | 11:25:04 | 11:36:28 | 11m23s | 0k | 12k | 119k | 929k | **1.06M** |
| ✅ integrate Review | 🟢 haiku | 11:36:28 | 11:42:34 | 6m05s | 0k | 0k | 60k | 5k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 11:42:34 | 11:51:45 | 9m11s | 0k | 0k | 60k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 11:51:46 | 11:51:57 | 0m10s | 0k | 2k | 33k | 33k | **69k** |
| ✅ reviewer round 2 | 🟣 opus | 11:51:57 | 11:53:50 | 1m52s | 0k | 12k | 135k | 630k | **778k** |
| ✅ events T4.12 | 🟢 haiku | 11:53:50 | 11:53:57 | 0m06s | 0k | 1k | 32k | 33k | **68k** |
| ✅ scribe T4.12 | 🟢 haiku | 11:53:57 | 11:54:29 | 0m32s | 0k | 7k | 48k | 167k | **223k** |
| ✅ explainer T4.12 | 🔵 sonnet | 11:53:57 | 11:55:03 | 1m06s | 0k | 10k | 70k | 210k | **291k** |
| ✅ docs check T4.12 1 | 🟢 haiku | 11:55:03 | 11:55:09 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ timings T4.12 | 🟢 haiku | 11:55:09 | 11:55:15 | 0m05s | 0k | 0k | 31k | 33k | **65k** |

### 5. ticket-run · 2026-12-16 12:04:01 to 12:05:09 · ⏱️ 1m07s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:04:01 | 12:05:09 | 1m07s | 4 |
| Waves | | | not run | 0 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 6k · 136k · 138k · **281k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.12 | 🟢 haiku | 12:04:01 | 12:04:25 | 0m23s | 0k | 3k | 37k | 34k | **75k** |
| ✅ outline 1/3 T4.12 | 🟢 haiku | 12:04:26 | 12:05:08 | 0m42s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T4.12 | 🟢 haiku | 12:04:26 | 12:05:08 | 0m42s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 3/3 T4.12 | 🟢 haiku | 12:04:26 | 12:05:09 | 0m43s | 0k | 1k | 33k | 34k | **69k** |

### 6. ticket-run · 2026-12-16 12:20:25 to 12:31:57 · ⏱️ 11m31s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:20:25 | 12:21:03 | 0m37s | 4 |
| Waves | | | not run | 0 |
| Verify | 12:21:04 | 12:30:07 | 9m03s | 2 |
| Review | | | not run | 0 |
| Finish | 12:30:07 | 12:31:57 | 1m49s | 5 |

Tokens of this run: 0k · 11k · 351k · 420k · **784k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.12 | 🟢 haiku | 12:20:25 | 12:20:51 | 0m25s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T4.12 | 🟢 haiku | 12:20:51 | 12:20:57 | 0m06s | 0k | 0k | 31k | 33k | **65k** |
| ✅ outline 2/3 T4.12 | 🟢 haiku | 12:20:51 | 12:21:03 | 0m12s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 3/3 T4.12 | 🟢 haiku | 12:20:51 | 12:20:58 | 0m07s | 0k | 1k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 12:21:04 | 12:29:56 | 8m52s | 0k | 0k | 58k | 9k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 12:29:57 | 12:30:07 | 0m09s | 0k | 2k | 32k | 33k | **68k** |
| ✅ events T4.12 | 🟢 haiku | 12:30:07 | 12:30:16 | 0m08s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T4.12 1 | 🟢 haiku | 12:30:17 | 12:30:26 | 0m09s | 0k | 0k | 31k | 33k | **65k** |
| ✅ explainer T4.12 (fix links) | 🔵 sonnet | 12:30:27 | 12:30:34 | 0m07s | 0k | 0k | 31k | 38k | **70k** |
| ✅ docs check T4.12 2 | 🟢 haiku | 12:30:34 | 12:31:24 | 0m50s | 0k | 0k | 3k | 61k | **65k** |
| ✅ integrator finish T4.12 | 🔵 sonnet | 12:31:25 | 12:31:57 | 0m32s | 0k | 0k | 31k | 76k | **108k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/adapter/pm/README.md` | K15. The status, the adapter table, the structure tree and the code graph sentence do not mention `linear`. The graph sentence still names ProjectToolAdapter (30 edges) as the most connected node, while the redrawn report puts LinearAdapter first with 42. Integration redraws only the graph, so add the row, the folder and the new counts by hand. T4.10 edits the same page. |
| `tests/contract/pm/linear/test_token.py`, `tests/contract/pm/linear/fake/server.py` | K10, K02. test_an_error_quoting_the_token_shows_it_masked passes the token as the error code, which the client never quotes, so the masking in client.py:243 is not exercised. Let fail_next take a message, send one that holds the token, and assert that `***` replaces it in the error and in the log. |
| `src/hscaffold/adapter/pm/linear/linear.py`, `tests/contract/pm/linear/test_board.py` | K14. When Linear refuses projects, ensure_milestone creates the phase's label, but create_item(milestone=...) neither puts that label on the issue nor reports it, so the phase shows on no item. Add the milestone as a label in that case. |
| `src/hscaffold/adapter/pm/linear/linear.py`, `tests/contract/pm/linear/test_board.py`, `tests/contract/pm/linear/fake/workspace.py` | K14. The `success` field of the mutations is selected but never read. A relation or a project answered with success false is reported as done, with exact true for a link. Raise SEProjectToolRefusedError when it is false. |
| `src/hscaffold/adapter/pm/linear/linear.py`, `src/hscaffold/adapter/pm/project_tool.py` | K14. The causes given by LinearAdapter have no final full stop, so the person reads an unfinished sentence, such as 'No team key is set in project-management.project'. The client's causes have one. The base `_error` adds a full stop only to its log line, so settle the convention there for every adapter. |
| `src/hscaffold/adapter/pm/linear/linear.py`, `src/hscaffold/adapter/pm/linear/README.md` | K14, K15. check_access reports read and write as granted after two read calls, so a read-only token looks sufficient until the first write fails. The approved plan accepts this. Say it in the README, and read the scopes of an OAuth token if Linear gives them. |
| `src/hscaffold/adapter/pm/linear/graphql/query.py`, `src/hscaffold/adapter/pm/linear/linear.py` | K12, K14. No document was ever run against Linear's schema. Before first use, check at least the `state` input of ProjectUpdate, which Linear may have replaced by a status id, and whether the labels of a team include those of the workspace, since a label of the same name may be refused. |
| `tests/contract/README.md`, `tests/contract/.graphify/graph.svg`, `tests/contract/.graphify/GRAPH_REPORT.md` | README owner task of tests/contract. The fix added fake/graphql_selection.py (GraphqlSelection), but the tree of tests/contract/README.md does not list it, and step 22 does not say that the stand-in now returns only the fields the query selects and pages its connections. The graph was drawn at 10:55, before the fix of 11:36, and holds no GraphqlSelection node. ReadmeSources leaves the folders under tests/ out, so no check reports it. Add the file to the tree, say what it does, and redraw the graph with `readmes.py graph --folder tests/contract`. |
| `src/hscaffold/adapter/pm/linear/README.md` | K15. The Code graph section says LinearAdapter has 42 edges, and the graph redrawn after the fix gives 45 (.graphify/GRAPH_REPORT.md line 19). Correct the number. |
| `tests/contract/pm/linear/fake/workspace.py` | K02. _team reads its page size at the path ["teams", "labels"], but the parsed tree is teams > nodes > labels, so first_at returns None and the first page always holds 50 labels, not the 100 the query asks for. The second-page test still passes, because TeamLabels follows the cursor. Use ["teams", "nodes", "labels"]. _issues can also call _page instead of repeating its paging. |
| `docs/tickets/T4.12/PROGRESS.md`, `src/hscaffold/adapter/pm/linear/graphql/query.py` | K12. The 10,000-point limit per query, its cost formula and the maximum of 250 nodes per connection are used by query.py and by the cost test, but neither the plan nor PROGRESS.md records them or says they were checked against Linear's documentation, as round 1 asked. Record them as an assumption and confirm them on a real workspace. |
| `src/hscaffold/adapter/pm/linear/linear.py`, `tests/contract/pm/linear/test_board.py` | K14. create_item reads every issue page, and every project page when a milestone is given, before each creation, so the cost of creating a board grows with the square of its size. At about 5,100 estimated points per page of 50 issues, a roadmap of some hundred tickets may meet Linear's hourly limit. Consider keeping the roadmap IDs and the projects read once for the life of the adapter, updated at each creation. |
| `src/hscaffold/adapter/pm/linear/linear.py`, `src/hscaffold/adapter/pm/linear/graphql/query.py` | K12, K14. list_items reads at most 20 labels and 30 inverse relations per issue, and nothing warns when an issue has more, so its BoardItem.labels or blocked_by is cut short. read_item reads 250 and 100. Select pageInfo { hasNextPage } on these connections and log a WARNING, or read the issue alone when it is true. |
