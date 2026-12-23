# T5.25: Progress

**Status:** 🟡 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)
- [🖥️ S-F5-01](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)
- [📌 REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📌 REQ-T06-06 Progress report every two minutes](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)
- [📌 REQ-T06-07 Timings, tokens and costs of each run](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)
- [📝 UC-F5-10 Follow the progress of the runs](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)
- [Architecture](../../technical/architecture.md#managed-files-and-the-orchestrator)
- [Performance](../../specs/05-non-functional/performance.md)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📝 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-22 21:44 | Plan written: 17 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-22 21:56 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-23 12:48 | Integrate (Waves) | runner | ✅ 7 integrated, 0 blocked, not committed |
| 2026-12-23 12:48 | Wave 1: 7 of 7 tasks done | workers | ✅ |
| 2026-12-23 12:48 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-23 12:48 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-23 12:48 | Wave 3: 3 of 3 tasks done | workers | ✅ |
| 2026-12-23 12:48 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-23 12:48 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-23 12:48 | Wave 5: 2 of 2 tasks done | workers | ✅ |
| 2026-12-23 12:48 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-23 12:48 | Verify 2 | verifier | ❌ 1 failures |
| 2026-12-23 12:48 | Stopped: environment problem (missing tool or module, Playwright timeouts on an overloaded machine, or checks.py past its Bash timeout), the person fixes the environment and re-runs. Open: checks.py : checks.py did not end within the Bash timeout | workflow | ❌ |
| 2026-12-23 12:48 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T5.25 on feature/T5.25; /ticket-run T5.25 continues it | workflow | ⚠️ |
| 2026-12-23 13:31 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-23 13:31 | Stopped: environment problem (missing tool or module, Playwright timeouts on an overloaded machine, or checks.py past its Bash timeout), the person fixes the environment and re-runs. Open: checks.py : checks.py did not end within the Bash timeout | workflow | ❌ |
| 2026-12-23 13:31 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T5.25 on feature/T5.25; /ticket-run T5.25 continues it | workflow | ⚠️ |
| 2026-12-23 14:24 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-23 14:24 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 14:24 | Verify 2 | verifier | ✅ passed |
| 2026-12-23 14:24 | Review 1 (full) | reviewer | ✅ 0 blocking, 4 follow-ups |
| 2026-12-23 14:24 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-23 14:50 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-23 14:50 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T5.25` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-22 21:31:48 |
| 🕒 Last activity | 2026-12-23 14:50:55 |
| ⏱️ **Overall ticket time** (first start to last activity) | **17h19m06s** |
| 🤖 Time with agents working (sum of runs) | 3h37m41s |
| ⏸️ Time between runs (approvals, fixes) | 13h41m24s |
| 🔁 Workflow runs | 7 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **21.33M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 32k · 38k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 133k | 2.51M | 5.39M | **8.03M** |
| 🔵 sonnet | 0k | 148k | 1.29M | 6.51M | **7.94M** |
| 🟣 opus | 0k | 90k | 300k | 4.96M | **5.36M** |
| **All models** | 0k | 371k | 4.09M | 16.86M | **21.33M** |

### 1. ticket-plan · 2026-12-22 21:31:48 to 21:44:26 · ⏱️ 12m37s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 21:31:48 | 21:32:55 | 1m06s | 3 |
| Check | 21:32:55 | 21:33:02 | 0m06s | 1 |
| Plan | 21:33:02 | 21:43:48 | 10m45s | 1 |
| Write | 21:43:48 | 21:44:26 | 0m37s | 2 |

Tokens of this run: 0k · 88k · 423k · 4.03M · **4.54M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T5.25 | 🟢 haiku | 21:31:48 | 21:31:54 | 0m05s | 0k | 0k | 32k | 34k | **66k** |
| ✅ claim T5.25 | 🟢 haiku | 21:31:54 | 21:32:00 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ ticket-writer T5.25 | 🔵 sonnet | 21:32:01 | 21:32:55 | 0m54s | 0k | 9k | 81k | 601k | **692k** |
| ✅ check TICKET.md T5.25 | 🟢 haiku | 21:32:55 | 21:33:02 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T5.25 | 🟣 opus | 21:33:02 | 21:43:48 | 10m45s | 0k | 76k | 179k | 3.25M | **3.51M** |
| ✅ plan.py write T5.25 | 🟢 haiku | 21:43:48 | 21:43:52 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T5.25 | 🟢 haiku | 21:43:52 | 21:44:26 | 0m33s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2026-12-23 11:23:09 to 12:49:03 · ⏱️ 1h25m54s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 11:23:09 | 11:24:01 | 0m52s | 4 |
| Waves | 11:24:03 | 12:12:35 | 48m32s | 23 |
| Verify | 12:12:36 | 12:48:53 | 36m17s | 5 |
| Review | | | not run | 0 |
| Finish | 12:48:54 | 12:49:03 | 0m09s | 1 |

Tokens of this run: 0k · 179k · 1.81M · 8.61M · **10.60M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.25 | 🟢 haiku | 11:23:09 | 11:23:43 | 0m34s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/3 T5.25 | 🟢 haiku | 11:23:44 | 11:23:51 | 0m07s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 2/3 T5.25 | 🟢 haiku | 11:23:44 | 11:24:01 | 0m17s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 3/3 T5.25 | 🟢 haiku | 11:23:44 | 11:23:51 | 0m07s | 0k | 1k | 32k | 34k | **68k** |
| ✅ K01 test-writer | 🔵 sonnet | 11:24:03 | 11:33:09 | 9m06s | 0k | 11k | 58k | 257k | **327k** |
| ✅ K02 test-writer | 🔵 sonnet | 11:24:03 | 11:33:10 | 9m06s | 0k | 11k | 67k | 369k | **448k** |
| ✅ K03 test-writer | 🔵 sonnet | 11:24:04 | 11:31:01 | 6m56s | 0k | 12k | 87k | 433k | **534k** |
| ✅ K04 test-writer | 🔵 sonnet | 11:24:06 | 11:31:01 | 6m55s | 0k | 7k | 72k | 392k | **472k** |
| ✅ K05 test-writer | 🔵 sonnet | 11:24:06 | 11:33:11 | 9m04s | 0k | 4k | 48k | 182k | **235k** |
| ✅ K06 test-writer | 🔵 sonnet | 11:24:07 | 11:33:08 | 9m00s | 0k | 11k | 79k | 473k | **564k** |
| ✅ K07 test-writer | 🔵 sonnet | 11:24:08 | 11:33:07 | 8m58s | 0k | 12k | 92k | 837k | **941k** |
| ✅ integrate Waves | 🟢 haiku | 11:33:11 | 11:33:27 | 0m16s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K08 implementer | 🔵 sonnet | 11:33:28 | 11:41:54 | 8m26s | 0k | 12k | 80k | 413k | **505k** |
| ✅ K12 implementer | 🔵 sonnet | 11:33:29 | 11:41:00 | 7m30s | 0k | 4k | 52k | 225k | **283k** |
| ✅ K13 implementer | 🔵 sonnet | 11:33:30 | 11:38:36 | 5m06s | 0k | 4k | 49k | 265k | **320k** |
| ✅ integrate Waves | 🟢 haiku | 11:41:54 | 11:42:04 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K09 implementer | 🔵 sonnet | 11:42:05 | 11:55:55 | 13m49s | 0k | 8k | 59k | 300k | **369k** |
| ✅ K11 implementer | 🔵 sonnet | 11:42:06 | 11:53:59 | 11m53s | 0k | 2k | 53k | 241k | **297k** |
| ✅ K14 implementer | 🔵 sonnet | 11:42:06 | 11:54:27 | 12m20s | 0k | 7k | 91k | 313k | **413k** |
| ✅ integrate Waves | 🟢 haiku | 11:55:55 | 11:56:04 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K10 implementer | 🔵 sonnet | 11:56:05 | 12:07:23 | 11m17s | 0k | 3k | 59k | 172k | **235k** |
| ✅ K15 implementer | 🔵 sonnet | 11:56:06 | 12:08:37 | 12m30s | 0k | 2k | 47k | 125k | **175k** |
| ✅ integrate Waves | 🟢 haiku | 12:08:37 | 12:08:48 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K16 doc-writer | 🟢 haiku | 12:08:50 | 12:12:01 | 3m10s | 0k | 25k | 101k | 2.10M | **2.23M** |
| ✅ K17 doc-writer | 🟢 haiku | 12:08:50 | 12:10:32 | 1m41s | 0k | 12k | 79k | 840k | **931k** |
| ✅ K16 doc-writer | 🟢 haiku | 12:12:02 | 12:12:26 | 0m23s | 0k | 2k | 36k | 160k | **199k** |
| ✅ integrate Waves | 🟢 haiku | 12:12:26 | 12:12:35 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 12:12:36 | 12:31:19 | 18m43s | 0k | 0k | 61k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 12:31:19 | 12:31:37 | 0m17s | 0k | 4k | 35k | 33k | **73k** |
| ✅ DOC-PLAN.md scribe (fix) | 🟢 haiku | 12:31:37 | 12:42:00 | 10m22s | 0k | 1k | 75k | 71k | **148k** |
| ✅ verifier round 2 | 🟢 haiku | 12:42:00 | 12:48:47 | 6m47s | 0k | 0k | 59k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 12:48:47 | 12:48:53 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ events T5.25 | 🟢 haiku | 12:48:54 | 12:49:03 | 0m09s | 0k | 1k | 33k | 34k | **70k** |

### 3. ticket-run · 2026-12-23 12:51:09 to 13:07:24 · ⏱️ 16m15s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:51:09 | 12:52:17 | 1m08s | 4 |
| Waves | | | not run | 0 |
| Verify | 12:52:17 | 13:07:24 | 15m06s | 1 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 7k · 160k · 141k · **309k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.25 | 🟢 haiku | 12:51:09 | 12:52:05 | 0m56s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/3 T5.25 | 🟢 haiku | 12:52:05 | 12:52:16 | 0m10s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 2/3 T5.25 | 🟢 haiku | 12:52:05 | 12:52:16 | 0m11s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 3/3 T5.25 | 🟢 haiku | 12:52:05 | 12:52:17 | 0m12s | 0k | 1k | 32k | 33k | **67k** |
| 🔄 verifier round 1 | 🟢 haiku | 12:52:17 | 13:07:24 | 15m06s | 0k | 0k | 27k | 4k | **32k** |

### 4. ticket-run · 2026-12-23 12:55:20 to 13:02:03 · ⏱️ 6m43s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:55:20 | 12:58:25 | 3m05s | 4 |
| Waves | | | not run | 0 |
| Verify | 12:58:25 | 13:02:03 | 3m37s | 1 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 7k · 132k · 137k · **278k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.25 | 🟢 haiku | 12:55:20 | 12:57:40 | 2m20s | 0k | 3k | 35k | 35k | **75k** |
| ✅ outline 1/3 T5.25 | 🟢 haiku | 12:57:41 | 12:58:25 | 0m44s | 0k | 1k | 32k | 34k | **67k** |
| ✅ outline 2/3 T5.25 | 🟢 haiku | 12:57:41 | 12:57:48 | 0m07s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 3/3 T5.25 | 🟢 haiku | 12:57:41 | 12:58:10 | 0m29s | 0k | 1k | 32k | 34k | **67k** |
| 🔄 verifier round 1 | 🟢 haiku | 12:58:25 | 13:02:03 | 3m37s | 0k | 0k | 0k | 0k | **0k** |

### 5. ticket-run · 2026-12-23 13:08:22 to 13:31:15 · ⏱️ 22m52s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 13:08:22 | 13:10:30 | 2m08s | 4 |
| Waves | | | not run | 0 |
| Verify | 13:10:31 | 13:30:18 | 19m47s | 3 |
| Review | | | not run | 0 |
| Finish | 13:30:18 | 13:31:15 | 0m56s | 1 |

Tokens of this run: 0k · 10k · 326k · 230k · **567k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.25 | 🟢 haiku | 13:08:22 | 13:09:01 | 0m38s | 0k | 3k | 36k | 36k | **77k** |
| ✅ outline 1/3 T5.25 | 🟢 haiku | 13:09:01 | 13:10:02 | 1m01s | 0k | 1k | 33k | 35k | **70k** |
| ✅ outline 2/3 T5.25 | 🟢 haiku | 13:09:01 | 13:09:30 | 0m29s | 0k | 1k | 33k | 35k | **70k** |
| ✅ outline 3/3 T5.25 | 🟢 haiku | 13:09:01 | 13:10:30 | 1m29s | 0k | 1k | 33k | 35k | **70k** |
| ✅ verifier round 1 | 🟢 haiku | 13:10:31 | 13:30:10 | 19m39s | 0k | 0k | 61k | 9k | **72k** |
| ✅ verifier round 1 | 🟢 haiku | 13:10:31 | 13:30:10 | 19m39s | 0k | 0k | 61k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 13:30:13 | 13:30:18 | 0m05s | 0k | 0k | 31k | 34k | **66k** |
| ✅ events T5.25 | 🟢 haiku | 13:30:18 | 13:31:15 | 0m56s | 0k | 1k | 32k | 34k | **68k** |

### 6. ticket-run · 2026-12-23 13:35:06 to 14:26:33 · ⏱️ 51m26s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 13:35:06 | 13:36:14 | 1m08s | 4 |
| Waves | | | not run | 0 |
| Verify | 13:36:15 | 14:21:48 | 45m33s | 7 |
| Review | 14:21:48 | 14:24:23 | 2m34s | 1 |
| Finish | 14:24:23 | 14:26:33 | 2m09s | 5 |

Tokens of this run: 0k · 63k · 904k · 3.43M · **4.39M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.25 | 🟢 haiku | 13:35:06 | 13:35:52 | 0m45s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/3 T5.25 | 🟢 haiku | 13:35:52 | 13:36:13 | 0m20s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 2/3 T5.25 | 🟢 haiku | 13:35:52 | 13:36:14 | 0m21s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 3/3 T5.25 | 🟢 haiku | 13:35:52 | 13:36:13 | 0m20s | 0k | 1k | 32k | 33k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 13:36:15 | 13:52:02 | 15m47s | 0k | 0k | 59k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 13:52:03 | 13:52:19 | 0m16s | 0k | 4k | 35k | 34k | **73k** |
| ✅ DOC-PLAN.md scribe (fix) | 🟢 haiku | 13:52:19 | 14:02:48 | 10m28s | 0k | 1k | 71k | 116k | **190k** |
| ✅ FIX-docs/tickets/T5.25/PROGRESS.md doc-writer (fix) | 🟢 haiku | 13:52:20 | 13:52:48 | 0m28s | 0k | 3k | 37k | 200k | **240k** |
| ✅ integrate Verify | 🟢 haiku | 14:02:48 | 14:02:56 | 0m08s | 0k | 0k | 34k | 31k | **66k** |
| ✅ verifier round 2 | 🟢 haiku | 14:02:57 | 14:21:34 | 18m37s | 0k | 0k | 65k | 4k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 14:21:35 | 14:21:48 | 0m13s | 0k | 3k | 34k | 34k | **72k** |
| ✅ reviewer round 1 | 🟣 opus | 14:21:48 | 14:24:23 | 2m34s | 0k | 13k | 121k | 1.71M | **1.85M** |
| ✅ events T5.25 | 🟢 haiku | 14:24:23 | 14:24:30 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ scribe T5.25 | 🟢 haiku | 14:24:30 | 14:24:57 | 0m27s | 0k | 6k | 52k | 178k | **237k** |
| ✅ explainer T5.25 | 🔵 sonnet | 14:24:30 | 14:26:23 | 1m52s | 0k | 18k | 164k | 866k | **1.05M** |
| ✅ docs check T5.25 1 | 🟢 haiku | 14:26:23 | 14:26:27 | 0m04s | 0k | 0k | 31k | 34k | **66k** |
| ✅ timings T5.25 | 🟢 haiku | 14:26:28 | 14:26:33 | 0m04s | 0k | 0k | 31k | 34k | **66k** |

### 7. ticket-run · 2026-12-23 14:29:03 to 14:50:55 · ⏱️ 21m52s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:29:03 | 14:29:45 | 0m42s | 4 |
| Waves | | | not run | 0 |
| Verify | 14:29:46 | 14:50:35 | 20m49s | 2 |
| Review | | | not run | 0 |
| Finish | 14:50:35 | 14:50:55 | 0m19s | 3 |

Tokens of this run: 0k · 13k · 334k · 286k · **634k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.25 | 🟢 haiku | 14:29:03 | 14:29:36 | 0m33s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/3 T5.25 | 🟢 haiku | 14:29:37 | 14:29:42 | 0m05s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 2/3 T5.25 | 🟢 haiku | 14:29:37 | 14:29:45 | 0m08s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 3/3 T5.25 | 🟢 haiku | 14:29:37 | 14:29:43 | 0m06s | 0k | 1k | 32k | 34k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 14:29:46 | 14:50:22 | 20m35s | 0k | 0k | 61k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 14:50:22 | 14:50:35 | 0m13s | 0k | 4k | 35k | 34k | **73k** |
| ✅ events T5.25 | 🟢 haiku | 14:50:35 | 14:50:43 | 0m07s | 0k | 0k | 31k | 34k | **66k** |
| ✅ docs check T5.25 1 | 🟢 haiku | 14:50:45 | 14:50:49 | 0m03s | 0k | 0k | 31k | 34k | **66k** |
| 🔄 integrator finish T5.25 | 🔵 sonnet | 14:50:49 | 14:50:55 | 0m05s | 0k | 0k | 39k | 34k | **75k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/module/ticket/agent/agent.py src/hscaffold/module/ticket/run/integration/integration.py src/hscaffold/module/spec/generation/agent/agent.py src/hscaffold/module/spec/mockup/generation/generation.py src/hscaffold/module/rule/efficiency/writing/writing.py tests/module/ticket/agent/test_agent.py tests/module/ticket/run/integration/test_integration.py | Only TaskWorker reads the turn limit from the catalogue (line 167 of worker.py) and records a step. The ticket agent, the integrator, spec generation and the efficiency writer still call AgentRunRequestBuilder().build without max_turns and record no step. This matches the approved plan, and every packaged catalogue entry is `not-known` today, so nothing visible changes yet. Pass builder.turn_limit(adapter, tier) to these builders as well, record their steps, and test each one, before the first non-null turn-limit ships. |
| src/hscaffold/model/engine/orchestrator/run/progress/README.md | The field table row `AgentEvidence \| turns, turn_limit \| ... a whole number of 0 or more` is wrong for turn_limit: validate_turn_limit refuses values below 1 and only turns accepts 0. Split the row so turn_limit reads 'a whole number of 1 or more, never a bool'. |
| src/hscaffold/engine/orchestrator/run/progress/state/state.py tests/engine/orchestrator/run/progress/state/test_state.py | AgentStateJudge.judge (last line) always sets `stopped` to `not evidence.live`, so a snapshot that already says stopped=True is reset to False when the evidence says live. No source sets both today. Decide which input wins (for example `snapshot.stopped or not evidence.live`) and pin it with a test. |
| src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/evidence.py src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/evidence.py | AgentEvidence and RunEvidence take snake_case keys (task_id, last_row_at, blocked_by), unlike AgentStep and AgentCall, which use a kebab-case alias_generator. They are in-memory only for now, like RunSnapshot. When T5.07's journal reader fills them from a file, give them the kebab-case aliases. |
