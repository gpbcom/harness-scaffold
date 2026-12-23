# 🎫 T8.01: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🗃️ E-F8-01](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)
- [🗃️ E-F8-02](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md)
- [🗃️ E-F8-03](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)
- [🗃️ E-F8-04](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)
- [📜 D21](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)
- [📜 D37](../../specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- [📏 BR-F8-03 Every bug cites the specification it contradicts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
- [📝 UC-F8-01 Draw the personas from the specifications](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md)
- [📝 UC-F8-02 Plan the scenarios of a release](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md)
- [📝 UC-F8-04 Judge the results deterministically](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md)
- [📜 D14 The QA fleet is a module built with Harness-Scaffold](../../specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-17 20:41 | Plan written: 22 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-18 09:11 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-18 11:12 | Integrate (Waves) | runner | ✅ 9 integrated, 0 blocked, not committed |
| 2026-12-18 11:12 | Wave 1: 9 of 9 tasks done | workers | ✅ |
| 2026-12-18 11:12 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-18 11:12 | Wave 2: 1 of 1 tasks done | workers | ✅ |
| 2026-12-18 11:12 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-18 11:12 | Wave 3: 5 of 5 tasks done | workers | ✅ |
| 2026-12-18 11:12 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-18 11:12 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-18 11:12 | Wave 5: 2 of 2 tasks done | workers | ✅ |
| 2026-12-18 11:12 | Wave 6: 2 of 2 tasks done | workers | ✅ |
| 2026-12-18 11:12 | Wave 7: 2 of 2 tasks done | workers | ✅ |
| 2026-12-18 11:12 | Verify 1 | verifier | ❌ 10 failures |
| 2026-12-18 11:12 | Integrate (Verify) | runner | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-18 11:12 | Verify 2 | verifier | ❌ 3 failures |
| 2026-12-18 11:12 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-18 11:12 | Verify 3 | verifier | ✅ passed |
| 2026-12-18 11:12 | Review 1 (full) | reviewer | ✅ 0 blocking, 4 follow-ups |
| 2026-12-18 11:12 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-18 11:27 | The person reviewed the code and approved the push | 👤 person | 🟢 |
| 2026-12-18 11:43 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-18 11:43 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T8.01` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-17 20:23:47 |
| 🕒 Last activity | 2026-12-18 11:43:48 |
| ⏱️ **Overall ticket time** (first start to last activity) | **15h20m01s** |
| 🤖 Time with agents working (sum of runs) | 2h35m12s |
| ⏸️ Time between runs (approvals, fixes) | 12h44m48s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **22.97M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 49k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 127k | 1.86M | 4.19M | **6.17M** |
| 🔵 sonnet | 0k | 266k | 1.74M | 10.69M | **12.69M** |
| 🟣 opus | 0k | 92k | 364k | 3.65M | **4.11M** |
| **All models** | 0k | 486k | 3.96M | 18.52M | **22.97M** |

### 1. ticket-plan · 2026-12-17 20:23:47 to 20:41:31 · ⏱️ 17m44s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:23:47 | 20:26:41 | 2m54s | 3 |
| Check | 20:26:41 | 20:31:07 | 4m25s | 1 |
| Plan | 20:31:08 | 20:41:11 | 10m03s | 1 |
| Write | 20:41:11 | 20:41:31 | 0m19s | 2 |

Tokens of this run: 0k · 87k · 475k · 1.53M · **2.09M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T8.01 | 🟢 haiku | 20:23:47 | 20:23:53 | 0m06s | 0k | 0k | 33k | 35k | **69k** |
| ✅ claim T8.01 | 🟢 haiku | 20:23:55 | 20:25:01 | 1m05s | 0k | 0k | 33k | 35k | **69k** |
| ✅ ticket-writer T8.01 | 🔵 sonnet | 20:25:07 | 20:26:41 | 1m34s | 0k | 9k | 78k | 522k | **610k** |
| ✅ check TICKET.md T8.01 | 🟢 haiku | 20:26:41 | 20:31:07 | 4m25s | 0k | 0k | 33k | 36k | **70k** |
| ✅ planner T8.01 | 🟣 opus | 20:31:08 | 20:41:11 | 10m03s | 0k | 75k | 228k | 826k | **1.13M** |
| ✅ plan.py write T8.01 | 🟢 haiku | 20:41:11 | 20:41:17 | 0m05s | 0k | 0k | 33k | 35k | **69k** |
| ✅ check PLAN.md T8.01 | 🟢 haiku | 20:41:18 | 20:41:31 | 0m12s | 0k | 1k | 34k | 36k | **72k** |

### 2. ticket-run · 2026-12-18 09:12:15 to 11:13:37 · ⏱️ 2h01m22s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 09:12:15 | 09:12:47 | 0m32s | 4 |
| Waves | 09:12:47 | 10:16:30 | 1h03m42s | 29 |
| Verify | 10:16:30 | 11:09:20 | 52m49s | 17 |
| Review | 11:09:21 | 11:12:05 | 2m44s | 1 |
| Finish | 11:12:05 | 11:13:37 | 1m32s | 5 |

Tokens of this run: 0k · 382k · 3.08M · 16.68M · **20.14M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T8.01 | 🟢 haiku | 09:12:15 | 09:12:39 | 0m23s | 0k | 3k | 38k | 32k | **74k** |
| ✅ outline 1/3 T8.01 | 🟢 haiku | 09:12:39 | 09:12:47 | 0m08s | 0k | 2k | 32k | 34k | **69k** |
| ✅ outline 2/3 T8.01 | 🟢 haiku | 09:12:39 | 09:12:46 | 0m07s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 3/3 T8.01 | 🟢 haiku | 09:12:39 | 09:12:46 | 0m07s | 0k | 1k | 33k | 34k | **69k** |
| ✅ K01 test-writer | 🔵 sonnet | 09:12:47 | 09:15:18 | 2m30s | 0k | 3k | 38k | 165k | **207k** |
| ✅ K02 test-writer | 🔵 sonnet | 09:12:48 | 09:14:38 | 1m50s | 0k | 9k | 49k | 278k | **338k** |
| ✅ K03 test-writer | 🔵 sonnet | 09:12:48 | 09:16:16 | 3m27s | 0k | 16k | 56k | 406k | **478k** |
| ✅ K04 test-writer | 🔵 sonnet | 09:12:48 | 09:15:50 | 3m01s | 0k | 16k | 56k | 342k | **416k** |
| ✅ K05 test-writer | 🔵 sonnet | 09:12:49 | 09:15:53 | 3m04s | 0k | 16k | 57k | 237k | **311k** |
| ✅ K06 test-writer | 🔵 sonnet | 09:12:49 | 09:14:31 | 1m41s | 0k | 8k | 51k | 167k | **227k** |
| ✅ K07 test-writer | 🔵 sonnet | 09:12:49 | 09:14:51 | 2m01s | 0k | 7k | 44k | 171k | **223k** |
| ✅ K08 test-writer | 🔵 sonnet | 09:12:49 | 09:15:47 | 2m57s | 0k | 18k | 69k | 636k | **724k** |
| ✅ K09 test-writer | 🔵 sonnet | 09:14:31 | 09:16:18 | 1m47s | 0k | 11k | 64k | 472k | **548k** |
| ✅ integrate Waves | 🟢 haiku | 09:16:18 | 09:16:59 | 0m41s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K10 implementer | 🔵 sonnet | 09:17:00 | 09:18:50 | 1m49s | 0k | 6k | 44k | 260k | **311k** |
| ✅ integrate Waves | 🟢 haiku | 09:19:25 | 09:26:24 | 6m59s | 0k | 0k | 61k | 5k | **67k** |
| ✅ K11 implementer | 🔵 sonnet | 09:26:26 | 09:28:53 | 2m27s | 0k | 12k | 63k | 433k | **508k** |
| ✅ K12 implementer | 🔵 sonnet | 09:26:26 | 09:28:37 | 2m11s | 0k | 13k | 71k | 612k | **698k** |
| ✅ K13 implementer | 🔵 sonnet | 09:26:26 | 09:29:38 | 3m11s | 0k | 23k | 86k | 771k | **881k** |
| ✅ K14 implementer | 🔵 sonnet | 09:26:27 | 09:29:27 | 3m00s | 0k | 19k | 78k | 858k | **955k** |
| ✅ K15 implementer | 🔵 sonnet | 09:26:27 | 09:28:01 | 1m34s | 0k | 8k | 56k | 402k | **468k** |
| ✅ integrate Waves | 🟢 haiku | 09:30:25 | 09:39:07 | 8m42s | 0k | 0k | 61k | 5k | **68k** |
| ✅ K16 implementer | 🔵 sonnet | 09:39:08 | 09:40:52 | 1m43s | 0k | 3k | 49k | 386k | **440k** |
| ✅ integrate Waves | 🟢 haiku | 09:42:41 | 09:51:16 | 8m34s | 0k | 0k | 60k | 5k | **67k** |
| ✅ K17 implementer | 🔵 sonnet | 09:51:16 | 09:53:43 | 2m26s | 0k | 7k | 58k | 296k | **362k** |
| ✅ K21 doc-writer | 🟢 haiku | 09:51:17 | 09:52:59 | 1m42s | 0k | 16k | 103k | 1.05M | **1.18M** |
| ✅ integrate Waves | 🟢 haiku | 09:54:28 | 10:02:48 | 8m20s | 0k | 0k | 60k | 5k | **67k** |
| ✅ K18 implementer | 🔵 sonnet | 10:02:48 | 10:05:15 | 2m26s | 0k | 15k | 93k | 943k | **1.05M** |
| ✅ K19 implementer | 🔵 sonnet | 10:02:49 | 10:04:21 | 1m32s | 0k | 8k | 75k | 392k | **475k** |
| ✅ integrate Waves | 🟢 haiku | 10:05:16 | 10:12:12 | 6m56s | 0k | 0k | 64k | 2k | **67k** |
| ✅ K20 doc-writer | 🟢 haiku | 10:12:12 | 10:13:48 | 1m35s | 0k | 18k | 85k | 917k | **1.02M** |
| ✅ K22 doc-writer | 🟢 haiku | 10:12:12 | 10:16:17 | 4m04s | 0k | 12k | 83k | 927k | **1.02M** |
| ✅ integrate Waves | 🟢 haiku | 10:16:17 | 10:16:30 | 0m12s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 10:16:30 | 10:33:08 | 16m38s | 0k | 3k | 70k | 95k | **168k** |
| ✅ verdict page 0 | 🟢 haiku | 10:33:09 | 10:33:30 | 0m21s | 0k | 5k | 37k | 34k | **77k** |
| ✅ verdict page 3 | 🟢 haiku | 10:33:30 | 10:34:08 | 0m38s | 0k | 11k | 40k | 34k | **86k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 10:34:09 | 10:34:35 | 0m26s | 0k | 2k | 46k | 226k | **274k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 10:34:09 | 10:34:30 | 0m21s | 0k | 1k | 40k | 123k | **164k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 10:34:09 | 10:34:35 | 0m25s | 0k | 2k | 42k | 169k | **213k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 10:34:10 | 10:34:36 | 0m26s | 0k | 2k | 40k | 171k | **214k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 10:34:10 | 10:34:47 | 0m36s | 0k | 3k | 47k | 288k | **340k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 10:34:10 | 10:34:39 | 0m28s | 0k | 2k | 40k | 127k | **170k** |
| ✅ integrate Verify | 🟢 haiku | 10:34:48 | 10:35:01 | 0m13s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 10:35:02 | 10:51:14 | 16m12s | 0k | 2k | 63k | 9k | **75k** |
| ✅ verdict page 0 | 🟢 haiku | 10:51:14 | 10:51:47 | 0m32s | 0k | 8k | 39k | 34k | **82k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 10:51:47 | 10:52:02 | 0m14s | 0k | 1k | 34k | 118k | **154k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 10:51:48 | 10:52:24 | 0m36s | 0k | 3k | 51k | 353k | **408k** |
| ✅ integrate Verify | 🟢 haiku | 10:52:25 | 10:52:34 | 0m09s | 0k | 0k | 32k | 69k | **103k** |
| ✅ verifier round 3 | 🟢 haiku | 10:52:36 | 11:08:56 | 16m20s | 0k | 0k | 61k | 9k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 11:08:57 | 11:09:20 | 0m23s | 0k | 6k | 37k | 34k | **78k** |
| ✅ reviewer round 1 | 🟣 opus | 11:09:21 | 11:12:05 | 2m44s | 0k | 17k | 136k | 2.82M | **2.98M** |
| ✅ events T8.01 | 🟢 haiku | 11:12:05 | 11:12:13 | 0m07s | 0k | 1k | 34k | 35k | **72k** |
| ✅ scribe T8.01 | 🟢 haiku | 11:12:13 | 11:12:36 | 0m23s | 0k | 5k | 52k | 131k | **189k** |
| ✅ explainer T8.01 | 🔵 sonnet | 11:12:13 | 11:13:22 | 1m09s | 0k | 9k | 74k | 314k | **397k** |
| ✅ docs check T8.01 1 | 🟢 haiku | 11:13:22 | 11:13:31 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T8.01 | 🟢 haiku | 11:13:32 | 11:13:37 | 0m05s | 0k | 0k | 32k | 34k | **67k** |

### 3. ticket-run · 2026-12-18 11:27:42 to 11:43:48 · ⏱️ 16m06s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 11:27:42 | 11:35:04 | 7m22s | 4 |
| Waves | | | not run | 0 |
| Verify | 11:35:04 | 11:43:13 | 8m08s | 2 |
| Review | | | not run | 0 |
| Finish | 11:43:13 | 11:43:48 | 0m35s | 5 |

Tokens of this run: 0k · 17k · 408k · 314k · **740k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T8.01 | 🟢 haiku | 11:27:42 | 11:34:52 | 7m09s | 0k | 3k | 65k | 5k | **75k** |
| ✅ outline 1/3 T8.01 | 🟢 haiku | 11:34:52 | 11:34:58 | 0m05s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 2/3 T8.01 | 🟢 haiku | 11:34:52 | 11:35:04 | 0m12s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 3/3 T8.01 | 🟢 haiku | 11:34:52 | 11:35:04 | 0m12s | 0k | 1k | 33k | 34k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 11:35:04 | 11:42:52 | 7m47s | 0k | 0k | 65k | 4k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 11:42:53 | 11:43:13 | 0m19s | 0k | 6k | 37k | 34k | **78k** |
| ✅ events T8.01 | 🟢 haiku | 11:43:13 | 11:43:17 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T8.01 1 | 🟢 haiku | 11:43:18 | 11:43:29 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ explainer T8.01 (fix links) | 🔵 sonnet | 11:43:29 | 11:43:39 | 0m10s | 0k | 0k | 37k | 34k | **72k** |
| ✅ docs check T8.01 2 | 🟢 haiku | 11:43:39 | 11:43:46 | 0m06s | 0k | 0k | 3k | 63k | **67k** |
| 🔄 integrator finish T8.01 | 🔵 sonnet | 11:43:46 | 11:43:48 | 0m01s | 0k | 0k | 34k | 0k | **34k** |
<!-- /timings -->
