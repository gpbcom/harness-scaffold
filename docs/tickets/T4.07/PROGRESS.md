# 🎫 T4.07: CI pipeline per Git host: progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
- [📌 REQ-T07-04: Drift check](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)
- [📜 D15: Managed files plus overrides](../../specs/06-decisions/product/d15-managed-files-plus-overrides.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔌 I-T03-01: Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [⚙️ T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-17 20:49 | Plan written: 25 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-17 20:54 | Plan fixed: 25 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-18 09:10 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-19 00:10 | No task owned src/hscaffold/extension/adapter/git/README.md: given to K19 | doc-writer | ➕ added |
| 2026-12-19 00:41 | Integrate (Waves) | runner | ✅ 9 integrated, 0 blocked, not committed |
| 2026-12-19 00:41 | Wave 1: 9 of 9 tasks done | workers | ✅ |
| 2026-12-19 00:41 | Wave 2: 1 blocking file(s) sent to their owners: tests/module/setup/generation/pipeline/test_render.py | workers | 🔁 |
| 2026-12-19 00:41 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 00:41 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-19 00:41 | Wave 2: 5 of 5 tasks done | workers | ✅ |
| 2026-12-19 00:41 | Wave 3: 1 blocking file(s) sent to their owners: src/hscaffold/conf/templates/adapter/git/github/pipeline/step.yml | workers | 🔁 |
| 2026-12-19 00:41 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 00:41 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-19 00:41 | Wave 4: 4 of 4 tasks done | workers | ✅ |
| 2026-12-19 00:41 | Integrate (Waves) | integrator | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-19 00:41 | Wave 5: 6 of 6 tasks done | workers | ✅ |
| 2026-12-19 00:41 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-19 00:41 | Verify 1: failing files no task of the plan owns: tests/telemetry/test_silence.py. K16 judges them (TKT-19) | workflow | ⚖️ |
| 2026-12-19 00:41 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-19 00:41 | Verify 2 | verifier | ✅ passed |
| 2026-12-19 00:41 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 5 follow-ups |
| 2026-12-19 00:41 | Review: src/hscaffold/extension/adapter/git/README.md blocked FIX-K19+K20+K21 and no task owned it: given to FIX-K19+K20+K21, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-19 00:41 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 00:41 | Stopped: checks failing. Open: pytest tests: ), | workflow | ❌ |
| 2026-12-19 00:41 | 1 failure(s) name no file, so no task could take them: pytest tests: ), | workflow | ⛔ |
| 2026-12-19 00:41 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T4.07 on feature/T4.07; /ticket-run T4.07 continues it | workflow | ⚠️ |
| 2026-12-19 11:44 | Verify 1 | verifier | ✅ passed |
| 2026-12-19 11:44 | Review continued: 1 blocking finding(s) of the previous run to confirm | reviewer | 🔁 |
| 2026-12-19 11:44 | Review 1 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2026-12-19 11:44 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-19 11:52 | The person reviewed the code and approved the push | 👤 person | 🟢 |
| 2026-12-19 12:23 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-19 12:23 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T4.07` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-17 20:23:47 |
| 🕒 Last activity | 2026-12-19 12:24:20 |
| ⏱️ **Overall ticket time** (first start to last activity) | **40h00m33s** |
| 🤖 Time with agents working (sum of runs) | 4h30m33s |
| ⏸️ Time between runs (approvals, fixes) | 35h30m00s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **27.71M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 33k · 66k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 154k | 2.46M | 6.84M | **9.46M** |
| 🔵 sonnet | 0k | 139k | 1.43M | 10.84M | **12.41M** |
| 🟣 opus | 0k | 130k | 753k | 4.96M | **5.84M** |
| **All models** | 0k | 424k | 4.65M | 22.64M | **27.71M** |

### 1. ticket-plan · 2026-12-17 20:23:47 to 20:54:40 · ⏱️ 30m53s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:23:47 | 20:29:30 | 5m43s | 3 |
| Check | 20:29:33 | 20:29:59 | 0m26s | 1 |
| Plan | 20:30:00 | 20:49:05 | 19m04s | 1 |
| Write | 20:49:05 | 20:54:40 | 5m34s | 5 |

Tokens of this run: 0k · 122k · 879k · 3.27M · **4.27M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T4.07 | 🟢 haiku | 20:23:47 | 20:24:55 | 1m07s | 0k | 0k | 33k | 35k | **69k** |
| ✅ claim T4.07 | 🟢 haiku | 20:24:56 | 20:25:11 | 0m14s | 0k | 0k | 33k | 35k | **69k** |
| ✅ ticket-writer T4.07 | 🔵 sonnet | 20:25:17 | 20:29:30 | 4m13s | 0k | 7k | 56k | 397k | **461k** |
| ✅ check TICKET.md T4.07 | 🟢 haiku | 20:29:33 | 20:29:59 | 0m26s | 0k | 0k | 33k | 36k | **70k** |
| ✅ planner T4.07 | 🟣 opus | 20:30:00 | 20:49:05 | 19m04s | 0k | 71k | 476k | 2.28M | **2.83M** |
| ✅ plan.py write T4.07 | 🟢 haiku | 20:49:05 | 20:49:10 | 0m05s | 0k | 0k | 33k | 35k | **69k** |
| ✅ check PLAN.md T4.07 | 🟢 haiku | 20:49:11 | 20:49:44 | 0m33s | 0k | 1k | 34k | 36k | **72k** |
| ✅ planner fix T4.07 | 🟣 opus | 20:49:44 | 20:54:19 | 4m34s | 0k | 39k | 108k | 344k | **491k** |
| ✅ plan.py write fix T4.07 | 🟢 haiku | 20:54:20 | 20:54:25 | 0m05s | 0k | 0k | 33k | 35k | **68k** |
| ✅ check PLAN.md fix T4.07 | 🟢 haiku | 20:54:25 | 20:54:40 | 0m14s | 0k | 1k | 34k | 35k | **71k** |

### 2. ticket-run · 2026-12-18 21:45:25 to 00:42:26 · ⏱️ 2h57m01s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 21:45:25 | 21:50:23 | 4m57s | 4 |
| Waves | 21:50:23 | 23:16:10 | 1h25m47s | 37 |
| Verify | 23:16:11 | 00:07:09 | 50m58s | 7 |
| Review | 00:07:10 | 00:41:52 | 34m42s | 7 |
| Finish | 00:41:52 | 00:42:26 | 0m34s | 2 |

Tokens of this run: 0k · 256k · 2.84M · 18.09M · **21.18M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.07 | 🟢 haiku | 21:45:25 | 21:46:13 | 0m47s | 0k | 3k | 34k | 34k | **73k** |
| ✅ outline 1/3 T4.07 | 🟢 haiku | 21:46:13 | 21:48:02 | 1m48s | 0k | 1k | 32k | 34k | **67k** |
| ✅ outline 2/3 T4.07 | 🟢 haiku | 21:46:13 | 21:50:23 | 4m09s | 0k | 2k | 32k | 34k | **68k** |
| ✅ outline 3/3 T4.07 | 🟢 haiku | 21:46:13 | 21:50:00 | 3m47s | 0k | 1k | 32k | 34k | **68k** |
| ✅ K02 test-writer | 🔵 sonnet | 21:50:23 | 21:53:01 | 2m38s | 0k | 3k | 46k | 319k | **370k** |
| ✅ K03 test-writer | 🔵 sonnet | 21:50:23 | 21:51:36 | 1m12s | 0k | 2k | 41k | 212k | **256k** |
| ✅ K04 test-writer | 🔵 sonnet | 21:50:24 | 21:52:39 | 2m15s | 0k | 3k | 44k | 314k | **362k** |
| ✅ K05 test-writer | 🔵 sonnet | 21:50:24 | 21:51:38 | 1m14s | 0k | 3k | 42k | 260k | **305k** |
| ✅ K06 test-writer | 🔵 sonnet | 21:50:24 | 21:53:38 | 3m14s | 0k | 14k | 80k | 803k | **899k** |
| ✅ K07 test-writer | 🔵 sonnet | 21:50:25 | 21:52:58 | 2m33s | 0k | 6k | 53k | 389k | **449k** |
| ✅ K08 test-writer | 🔵 sonnet | 21:50:25 | 21:52:46 | 2m21s | 0k | 5k | 47k | 314k | **367k** |
| ✅ K09 test-writer | 🔵 sonnet | 21:50:25 | 21:51:55 | 1m29s | 0k | 5k | 48k | 274k | **327k** |
| ✅ K10 test-writer | 🔵 sonnet | 21:51:36 | 21:54:38 | 3m01s | 0k | 9k | 62k | 671k | **743k** |
| ✅ integrate Waves | 🟢 haiku | 21:54:38 | 21:54:51 | 0m13s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K01 implementer | 🔵 sonnet | 21:54:53 | 21:55:10 | 0m17s | 0k | 0k | 33k | 116k | **151k** |
| ✅ K11 implementer | 🔵 sonnet | 21:54:53 | 21:59:14 | 4m20s | 0k | 4k | 49k | 539k | **593k** |
| ✅ K12 implementer | 🔵 sonnet | 21:54:54 | 21:58:07 | 3m13s | 0k | 3k | 41k | 298k | **343k** |
| ❌ K13 implementer | 🔵 sonnet | 21:54:54 | 21:58:10 | 3m15s | 0k | 4k | 43k | 304k | **352k** |
| ✅ K14 implementer | 🔵 sonnet | 21:54:55 | 21:58:41 | 3m46s | 0k | 5k | 49k | 526k | **582k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 22:06:08 | 22:07:08 | 0m59s | 0k | 1k | 35k | 159k | **196k** |
| ✅ integrate Waves | 🟢 haiku | 22:07:08 | 22:07:15 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K13 implementer | 🔵 sonnet | 22:07:16 | 22:09:21 | 2m04s | 0k | 6k | 50k | 503k | **560k** |
| ✅ integrate Waves | 🟢 haiku | 22:12:16 | 22:23:14 | 10m57s | 0k | 1k | 60k | 6k | **67k** |
| ❌ K15 implementer | 🔵 sonnet | 22:23:14 | 22:27:31 | 4m16s | 0k | 11k | 73k | 1.13M | **1.21M** |
| ✅ K12 implementer (fix) | 🔵 sonnet | 22:28:51 | 22:29:11 | 0m20s | 0k | 0k | 33k | 78k | **112k** |
| ✅ integrate Waves | 🟢 haiku | 22:29:15 | 22:38:50 | 9m34s | 0k | 0k | 59k | 6k | **66k** |
| ✅ K15 implementer | 🔵 sonnet | 22:38:50 | 22:45:26 | 6m35s | 0k | 14k | 75k | 1.45M | **1.54M** |
| ✅ integrate Waves | 🟢 haiku | 22:46:42 | 22:56:48 | 10m05s | 0k | 0k | 59k | 6k | **66k** |
| ✅ K16 implementer | 🔵 sonnet | 22:56:49 | 22:58:35 | 1m46s | 0k | 2k | 45k | 226k | **274k** |
| ✅ K17 implementer | 🔵 sonnet | 22:56:49 | 22:58:16 | 1m27s | 0k | 3k | 47k | 279k | **330k** |
| ✅ K18 implementer | 🔵 sonnet | 22:56:49 | 22:58:33 | 1m43s | 0k | 3k | 46k | 270k | **320k** |
| ✅ K24 doc-writer | 🟢 haiku | 22:56:50 | 22:58:01 | 1m11s | 0k | 10k | 70k | 663k | **744k** |
| ✅ integrate Waves | 🟢 haiku | 23:00:16 | 23:13:24 | 13m08s | 0k | 0k | 59k | 6k | **66k** |
| ✅ K19 doc-writer | 🟢 haiku | 23:13:25 | 23:14:51 | 1m25s | 0k | 13k | 72k | 932k | **1.02M** |
| ✅ K20 doc-writer | 🟢 haiku | 23:13:26 | 23:15:21 | 1m54s | 0k | 16k | 79k | 1.09M | **1.19M** |
| ✅ K21 doc-writer | 🟢 haiku | 23:13:26 | 23:14:37 | 1m10s | 0k | 10k | 64k | 564k | **639k** |
| ✅ K22 doc-writer | 🟢 haiku | 23:13:26 | 23:14:54 | 1m27s | 0k | 9k | 62k | 688k | **760k** |
| ✅ K23 doc-writer | 🟢 haiku | 23:13:27 | 23:14:29 | 1m02s | 0k | 8k | 61k | 646k | **717k** |
| ✅ K25 doc-writer | 🟢 haiku | 23:13:27 | 23:14:56 | 1m29s | 0k | 4k | 48k | 365k | **419k** |
| ✅ integrate Waves | 🟢 haiku | 23:15:21 | 23:15:31 | 0m09s | 0k | 0k | 31k | 33k | **66k** |
| ✅ integrator Waves | 🔵 sonnet | 23:15:32 | 23:16:10 | 0m38s | 0k | 1k | 51k | 266k | **319k** |
| ✅ verifier round 1 | 🟢 haiku | 23:16:11 | 23:33:35 | 17m24s | 0k | 1k | 69k | 0k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 23:33:36 | 23:33:54 | 0m18s | 0k | 4k | 35k | 33k | **73k** |
| ✅ K10 test-writer (fix) | 🔵 sonnet | 23:33:55 | 23:34:22 | 0m27s | 0k | 1k | 40k | 152k | **194k** |
| ✅ K16 implementer (fix) | 🔵 sonnet | 23:33:55 | 23:34:51 | 0m56s | 0k | 1k | 46k | 165k | **213k** |
| ✅ integrate Verify | 🟢 haiku | 23:34:52 | 23:35:04 | 0m11s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier round 2 | 🟢 haiku | 23:35:04 | 00:06:52 | 31m48s | 0k | 0k | 64k | 4k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 00:06:54 | 00:07:09 | 0m15s | 0k | 3k | 34k | 33k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 00:07:10 | 00:09:46 | 2m36s | 0k | 16k | 116k | 2.12M | **2.25M** |
| ❌ FIX-K19+K20+K21 doc-writer (fix) | 🟢 haiku | 00:09:47 | 00:10:06 | 0m19s | 0k | 2k | 50k | 128k | **181k** |
| ✅ adopt Review | 🟢 haiku | 00:10:07 | 00:10:15 | 0m07s | 0k | 0k | 31k | 33k | **65k** |
| ✅ FIX-K19+K20+K21 doc-writer (fix) | 🟢 haiku | 00:10:16 | 00:10:42 | 0m25s | 0k | 3k | 42k | 218k | **264k** |
| ✅ integrate Review | 🟢 haiku | 00:10:42 | 00:10:58 | 0m15s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier after review 1 | 🟢 haiku | 00:11:00 | 00:41:36 | 30m36s | 0k | 0k | 59k | 9k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 00:41:37 | 00:41:52 | 0m15s | 0k | 3k | 34k | 33k | **71k** |
| ✅ events T4.07 | 🟢 haiku | 00:41:52 | 00:42:02 | 0m10s | 0k | 2k | 35k | 34k | **72k** |
| ✅ scribe T4.07 | 🟢 haiku | 00:42:02 | 00:42:26 | 0m23s | 0k | 5k | 41k | 125k | **172k** |

### 3. ticket-run · 2026-12-19 11:14:56 to 11:45:54 · ⏱️ 30m57s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 11:14:56 | 11:26:57 | 12m00s | 4 |
| Waves | | | not run | 0 |
| Verify | 11:26:57 | 11:43:41 | 16m43s | 2 |
| Review | 11:43:41 | 11:44:10 | 0m28s | 1 |
| Finish | 11:44:10 | 11:45:54 | 1m44s | 5 |

Tokens of this run: 0k · 30k · 531k · 945k · **1.51M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.07 | 🟢 haiku | 11:14:56 | 11:26:46 | 11m49s | 0k | 4k | 64k | 6k | **75k** |
| ✅ outline 1/3 T4.07 | 🟢 haiku | 11:26:47 | 11:26:54 | 0m07s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 2/3 T4.07 | 🟢 haiku | 11:26:47 | 11:26:57 | 0m10s | 0k | 1k | 32k | 33k | **68k** |
| ✅ outline 3/3 T4.07 | 🟢 haiku | 11:26:47 | 11:26:55 | 0m08s | 0k | 1k | 32k | 33k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 11:26:57 | 11:43:27 | 16m29s | 0k | 0k | 63k | 4k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 11:43:28 | 11:43:41 | 0m12s | 0k | 2k | 36k | 30k | **70k** |
| ✅ reviewer round 1 | 🟣 opus | 11:43:41 | 11:44:10 | 0m28s | 0k | 2k | 51k | 213k | **268k** |
| ✅ events T4.07 | 🟢 haiku | 11:44:10 | 11:44:17 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ scribe T4.07 | 🟢 haiku | 11:44:17 | 11:44:33 | 0m15s | 0k | 3k | 43k | 116k | **163k** |
| ✅ explainer T4.07 | 🔵 sonnet | 11:44:17 | 11:45:35 | 1m17s | 0k | 9k | 78k | 370k | **458k** |
| ✅ docs check T4.07 1 | 🟢 haiku | 11:45:35 | 11:45:46 | 0m10s | 0k | 0k | 31k | 33k | **65k** |
| ✅ timings T4.07 | 🟢 haiku | 11:45:47 | 11:45:54 | 0m06s | 0k | 0k | 31k | 33k | **65k** |

### 4. ticket-run · 2026-12-19 11:52:39 to 12:24:20 · ⏱️ 31m40s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 11:52:39 | 12:05:25 | 12m46s | 4 |
| Waves | | | not run | 0 |
| Verify | 12:05:28 | 12:23:26 | 17m58s | 2 |
| Review | | | not run | 0 |
| Finish | 12:23:26 | 12:24:20 | 0m53s | 5 |

Tokens of this run: 0k · 15k · 397k · 336k · **749k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.07 | 🟢 haiku | 11:52:39 | 12:05:09 | 12m29s | 0k | 4k | 67k | 6k | **77k** |
| ✅ outline 1/3 T4.07 | 🟢 haiku | 12:05:09 | 12:05:25 | 0m16s | 0k | 1k | 33k | 35k | **70k** |
| ✅ outline 2/3 T4.07 | 🟢 haiku | 12:05:09 | 12:05:20 | 0m10s | 0k | 2k | 34k | 35k | **71k** |
| ✅ outline 3/3 T4.07 | 🟢 haiku | 12:05:09 | 12:05:19 | 0m10s | 0k | 1k | 34k | 35k | **71k** |
| ✅ verifier round 1 | 🟢 haiku | 12:05:28 | 12:23:10 | 17m42s | 0k | 0k | 62k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 12:23:12 | 12:23:26 | 0m13s | 0k | 3k | 35k | 34k | **73k** |
| ✅ events T4.07 | 🟢 haiku | 12:23:26 | 12:23:38 | 0m11s | 0k | 0k | 32k | 35k | **68k** |
| ✅ docs check T4.07 1 | 🟢 haiku | 12:23:40 | 12:23:49 | 0m08s | 0k | 0k | 32k | 34k | **68k** |
| ✅ explainer T4.07 (fix links) | 🔵 sonnet | 12:23:50 | 12:24:04 | 0m14s | 0k | 0k | 32k | 40k | **73k** |
| ✅ docs check T4.07 2 | 🟢 haiku | 12:24:04 | 12:24:17 | 0m12s | 0k | 0k | 3k | 63k | **67k** |
| 🔄 integrator finish T4.07 | 🔵 sonnet | 12:24:18 | 12:24:20 | 0m01s | 0k | 0k | 29k | 5k | **34k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/extension/adapter/git/github/README.md | Under 'What is not in it yet', the README lists 'The syntax check of the rendered file against GitHub's schema, which the pipeline tests will run'. tests/extension/adapter/git/pipeline/test_syntax.py already runs that check, so drop the bullet. Also, 'When `init` or `upgrade` runs, the file is written' should say that `upgrade` refreshes the pipeline only when the manifest already lists one (ScopeRender._has_pipeline, D47). |
| src/hscaffold/extension/pack/python/python.py tests/extension/pack/python/test_other_operations.py | TOOL_VERSIONS pins uv at "0.12". The pipelines install it as `uv==0.12.*` and `setup-uv` version `0.12.x`. Python 3.11 matches the skeleton's `requires-python`, but no spec or repository file confirms that uv 0.12 exists. Check the version against a published uv release, or record where it comes from. If it does not exist, every generated Python pipeline fails at the install step. |
| tests/extension/adapter/git/pipeline/schema/bitbucket.json tests/extension/adapter/git/pipeline/schema/gitlab.json tests/extension/adapter/git/pipeline/schema/github.json | The three host schemas are vendored as test fixtures with no record of their source or licence. Add a short provenance note (URL, date, licence) next to them, for example in tests/extension/adapter/git/README.md or a docstring of HostSchema. Confirm the licence of the Bitbucket schema in particular. Replacing the schemas with a fetch step is not needed. |
| docs/tickets/T4.07/TICKET.md | 'What it delivers' places the templates in `src/hscaffold/extension/adapter/git/<host>/templates/`. They are in `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/`, as the data-placement rule (YAML only in conf/) and `AppConfigFile.templates_of` require. The code is right, so record the difference in IMPLEMENTATION.md, or correct the roadmap row in a later ticket. |
| src/hscaffold/module/lifecycle/upgrade/render/render.py | `upgrade` adds a pipeline only when the manifest already lists one. A project generated on `plain` that later moves to GitHub, GitLab or Bitbucket therefore never gets its pipeline from `upgrade`. This is conservative and acceptable under D47. Record it as a known limit (lifecycle README or IMPLEMENTATION.md) and consider an explicit prompt in a later ticket. |
| docs/tickets/T4.07/tests-evidences/ | No file in tests-evidences/ records a `readmes.py check` run after the README fix. Add its output, which should be empty, so the person can see the check passed without running it again. |
