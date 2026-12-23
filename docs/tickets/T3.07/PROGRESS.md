# 🎫 T3.07: Specification checks: sections, IDs, links, navigation, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F4-03](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)
- [📏 BR-F4-07](../../specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)
- [📜 D29](../../specs/06-decisions/product/d29-flowcharts-are-mandatory.md)
- [🖥️ S-F4-01](../../specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md)
- [📏 BR-F4-01 One page per item, with its ID](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
- [📏 BR-F4-02 IDs never change and are never reused](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)
- [📏 BR-F4-03 A page keeps its template's sections, in order, none blank](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)
- [🗃️ E-F4-01 Specification page](../../specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md)
- [🗃️ E-F4-02 Specification ID](../../specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-16 12:16 | Plan written: 20 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-16 12:24 | Plan fixed: 20 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-16 12:38 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-16 13:17 | Two uncommitted changes dropped from the main checkout before K20: `model/spec/page/request.py` and the graph of `model/spec` | 👤 person | 🟢 |
| 2026-12-16 13:26 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-16 13:26 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-16 13:26 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-16 13:26 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-16 13:26 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-16 13:26 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-16 13:26 | Wave 4: 4 blocking file(s) sent to their owners: tests/module/spec/check/structure/test_section.py, tests/module/spec/check/structure/test_flowchart.py, tests/module/spec/check/structure/test_link.py, tests/module/spec/check/structure/test_navigation.py | workers | 🔁 |
| 2026-12-16 13:26 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-16 13:26 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-16 13:26 | Wave 4: 4 of 4 tasks done | workers | ✅ |
| 2026-12-16 13:26 | Wave 5: 1 blocking file(s) sent to their owners: src/hscaffold/module/spec/check/report/report.py | workers | 🔁 |
| 2026-12-16 13:26 | Waves: 1 blocking file(s) sent to their owners: tests/module/spec/check/report/test_report.py | workers | 🔁 |
| 2026-12-16 13:26 | Wave 5: 0 of 1 tasks done | workers | ❌ |
| 2026-12-16 13:26 | Stopped in wave 5: K17 not done | workflow | ❌ |
| 2026-12-16 14:42 | Wave 5: 1 blocking file(s) sent to their owners: tests/module/spec/check/test_check.py | workers | 🔁 |
| 2026-12-16 14:42 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-16 14:42 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-16 14:42 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-16 14:42 | Wave 6: 2 of 2 tasks done | workers | ✅ |
| 2026-12-16 14:42 | Wave 7: 1 of 1 tasks done | workers | ✅ |
| 2026-12-16 14:42 | Verify 1 (1 not applicable) | verifier | ❌ 1 failures |
| 2026-12-16 14:42 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-16 14:42 | Verify 2 (1 not applicable) | verifier | ✅ passed |
| 2026-12-16 14:42 | Review 1 (full) | reviewer | ⚠️ 3 blocking, 7 follow-ups |
| 2026-12-16 14:42 | Integrate (Review) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-16 14:42 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 2 follow-ups |
| 2026-12-16 14:42 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-16 15:11 | Links to a git-ignored file removed from three specification pages, with their three entries in the known findings (121 findings, 119 entries) | 👤 person | 🟢 |
| 2026-12-16 15:11 | Code reviewed, push approved | 👤 person | 🟢 |
| 2026-12-16 15:29 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-16 15:29 | Verify 1 (1 not applicable) | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T3.07` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-16 12:04:01 |
| 🕒 Last activity | 2026-12-16 15:36:21 |
| ⏱️ **Overall ticket time** (first start to last activity) | **3h32m19s** |
| 🤖 Time with agents working (sum of runs) | 2h50m20s |
| ⏸️ Time between runs (approvals, fixes) | 41m59s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **27.63M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 32k · 72k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 115k | 2.01M | 4.91M | **7.04M** |
| 🔵 sonnet | 0k | 264k | 2.08M | 14.78M | **17.12M** |
| 🟣 opus | 0k | 142k | 682k | 2.64M | **3.47M** |
| **All models** | 0k | 522k | 4.77M | 22.33M | **27.63M** |

### 1. ticket-plan · 2026-12-16 12:04:01 to 12:24:57 · ⏱️ 20m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 12:04:01 | 12:05:10 | 1m08s | 3 |
| Check | 12:05:10 | 12:05:45 | 0m34s | 3 |
| Plan | 12:05:46 | 12:15:58 | 10m11s | 1 |
| Write | 12:15:58 | 12:24:57 | 8m59s | 5 |

Tokens of this run: 0k · 135k · 722k · 2.78M · **3.64M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T3.07 | 🟢 haiku | 12:04:01 | 12:04:08 | 0m06s | 0k | 0k | 33k | 33k | **67k** |
| ✅ claim T3.07 | 🟢 haiku | 12:04:09 | 12:04:18 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ ticket-writer T3.07 | 🔵 sonnet | 12:04:18 | 12:05:10 | 0m51s | 0k | 8k | 85k | 568k | **662k** |
| ✅ check TICKET.md T3.07 | 🟢 haiku | 12:05:10 | 12:05:17 | 0m06s | 0k | 0k | 32k | 34k | **68k** |
| ✅ ticket-writer fix T3.07 | 🔵 sonnet | 12:05:17 | 12:05:39 | 0m22s | 0k | 2k | 39k | 282k | **324k** |
| ✅ check TICKET.md T3.07 | 🟢 haiku | 12:05:39 | 12:05:45 | 0m05s | 0k | 0k | 3k | 63k | **68k** |
| ✅ planner T3.07 | 🟣 opus | 12:05:46 | 12:15:58 | 10m11s | 0k | 76k | 250k | 1.05M | **1.38M** |
| ✅ plan.py write T3.07 | 🟢 haiku | 12:15:58 | 12:16:03 | 0m05s | 0k | 0k | 33k | 33k | **67k** |
| ✅ check PLAN.md T3.07 | 🟢 haiku | 12:16:04 | 12:16:12 | 0m08s | 0k | 1k | 34k | 35k | **70k** |
| ✅ planner fix T3.07 | 🟣 opus | 12:16:12 | 12:24:38 | 8m26s | 0k | 42k | 109k | 569k | **722k** |
| ✅ plan.py write fix T3.07 | 🟢 haiku | 12:24:38 | 12:24:44 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md fix T3.07 | 🟢 haiku | 12:24:44 | 12:24:57 | 0m12s | 0k | 1k | 34k | 35k | **70k** |

### 2. ticket-run · 2026-12-16 12:39:04 to 13:26:24 · ⏱️ 47m19s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:39:04 | 12:39:38 | 0m34s | 4 |
| Waves | 12:39:39 | 13:26:24 | 46m44s | 33 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 226k · 1.82M · 11.34M · **13.39M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.07 | 🟢 haiku | 12:39:04 | 12:39:27 | 0m22s | 0k | 3k | 34k | 34k | **72k** |
| ✅ outline 1/3 T3.07 | 🟢 haiku | 12:39:27 | 12:39:33 | 0m06s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 2/3 T3.07 | 🟢 haiku | 12:39:27 | 12:39:38 | 0m11s | 0k | 2k | 33k | 68k | **104k** |
| ✅ outline 3/3 T3.07 | 🟢 haiku | 12:39:27 | 12:39:35 | 0m07s | 0k | 1k | 31k | 33k | **66k** |
| ✅ K01 test-writer | 🔵 sonnet | 12:39:39 | 12:40:10 | 0m30s | 0k | 4k | 45k | 156k | **206k** |
| ✅ K02 test-writer | 🔵 sonnet | 12:39:39 | 12:41:09 | 1m30s | 0k | 13k | 60k | 321k | **395k** |
| ✅ K03 test-writer | 🔵 sonnet | 12:39:40 | 12:40:59 | 1m19s | 0k | 8k | 55k | 344k | **407k** |
| ✅ K04 test-writer | 🔵 sonnet | 12:39:40 | 12:40:58 | 1m17s | 0k | 11k | 49k | 362k | **423k** |
| ✅ K05 test-writer | 🔵 sonnet | 12:39:41 | 12:40:52 | 1m10s | 0k | 10k | 46k | 264k | **322k** |
| ✅ K06 test-writer | 🔵 sonnet | 12:39:41 | 12:40:25 | 0m43s | 0k | 5k | 44k | 255k | **305k** |
| ✅ K07 test-writer | 🔵 sonnet | 12:39:42 | 12:43:16 | 3m34s | 0k | 25k | 96k | 946k | **1.07M** |
| ✅ K08 test-writer | 🔵 sonnet | 12:39:42 | 12:41:11 | 1m28s | 0k | 5k | 49k | 226k | **282k** |
| ✅ integrate Waves | 🟢 haiku | 12:43:16 | 12:43:26 | 0m10s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K09 implementer | 🔵 sonnet | 12:43:27 | 12:44:27 | 0m59s | 0k | 4k | 46k | 214k | **264k** |
| ✅ K10 implementer | 🔵 sonnet | 12:43:27 | 12:44:08 | 0m40s | 0k | 1k | 39k | 77k | **118k** |
| ✅ K11 implementer | 🔵 sonnet | 12:43:28 | 12:44:42 | 1m13s | 0k | 5k | 54k | 436k | **496k** |
| ✅ integrate Waves | 🟢 haiku | 12:45:19 | 12:51:19 | 5m59s | 0k | 1k | 59k | 5k | **66k** |
| ✅ K12 implementer | 🔵 sonnet | 12:51:19 | 12:56:10 | 4m50s | 0k | 28k | 95k | 1.15M | **1.27M** |
| ✅ integrate Waves | 🟢 haiku | 12:56:43 | 13:01:26 | 4m42s | 0k | 0k | 34k | 30k | **66k** |
| ❌ K13 implementer | 🔵 sonnet | 13:01:26 | 13:04:35 | 3m08s | 0k | 10k | 67k | 616k | **694k** |
| ✅ K14 implementer | 🔵 sonnet | 13:01:26 | 13:06:13 | 4m46s | 0k | 11k | 63k | 991k | **1.07M** |
| ❌ K15 implementer | 🔵 sonnet | 13:01:27 | 13:05:05 | 3m38s | 0k | 14k | 64k | 788k | **866k** |
| ✅ K16 implementer | 🔵 sonnet | 13:01:27 | 13:02:46 | 1m18s | 0k | 4k | 46k | 312k | **362k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 13:06:48 | 13:07:05 | 0m17s | 0k | 1k | 37k | 115k | **154k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 13:06:48 | 13:07:08 | 0m19s | 0k | 1k | 38k | 199k | **239k** |
| ✅ integrate Waves | 🟢 haiku | 13:07:08 | 13:07:18 | 0m09s | 0k | 0k | 35k | 65k | **101k** |
| ✅ K13 implementer | 🔵 sonnet | 13:07:20 | 13:09:58 | 2m38s | 0k | 10k | 62k | 543k | **616k** |
| ✅ K15 implementer | 🔵 sonnet | 13:07:20 | 13:10:00 | 2m40s | 0k | 10k | 64k | 631k | **706k** |
| ✅ integrate Waves | 🟢 haiku | 13:10:37 | 13:15:35 | 4m58s | 0k | 0k | 32k | 33k | **66k** |
| ❌ K17 implementer | 🔵 sonnet | 13:15:35 | 13:17:21 | 1m45s | 0k | 7k | 81k | 740k | **829k** |
| ❌ K16 implementer (fix) | 🔵 sonnet | 13:17:54 | 13:18:08 | 0m13s | 0k | 1k | 36k | 39k | **77k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 13:18:08 | 13:18:21 | 0m12s | 0k | 1k | 38k | 78k | **118k** |
| ✅ integrate Waves | 🟢 haiku | 13:18:22 | 13:18:28 | 0m06s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K16 implementer (fix) | 🔵 sonnet | 13:18:29 | 13:18:46 | 0m17s | 0k | 1k | 38k | 124k | **164k** |
| ✅ integrate Waves | 🟢 haiku | 13:19:15 | 13:23:35 | 4m19s | 0k | 0k | 31k | 33k | **66k** |
| ❌ K17 implementer | 🔵 sonnet | 13:23:35 | 13:25:43 | 2m07s | 0k | 8k | 74k | 962k | **1.05M** |
| ✅ events T3.07 | 🟢 haiku | 13:26:15 | 13:26:24 | 0m08s | 0k | 2k | 33k | 34k | **70k** |

### 3. ticket-run · 2026-12-16 13:27:10 to 14:44:33 · ⏱️ 1h17m22s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 13:27:10 | 13:27:46 | 0m35s | 4 |
| Waves | 13:27:47 | 13:48:39 | 20m52s | 10 |
| Verify | 13:48:39 | 14:15:50 | 27m10s | 6 |
| Review | 14:15:50 | 14:42:55 | 27m04s | 8 |
| Finish | 14:42:55 | 14:44:33 | 1m38s | 5 |

Tokens of this run: 0k · 146k · 1.85M · 7.98M · **9.98M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.07 | 🟢 haiku | 13:27:10 | 13:27:32 | 0m22s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T3.07 | 🟢 haiku | 13:27:33 | 13:27:43 | 0m10s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 2/3 T3.07 | 🟢 haiku | 13:27:33 | 13:27:46 | 0m13s | 0k | 2k | 33k | 68k | **105k** |
| ✅ outline 3/3 T3.07 | 🟢 haiku | 13:27:33 | 13:27:40 | 0m07s | 0k | 1k | 32k | 33k | **67k** |
| ❌ K17 implementer | 🔵 sonnet | 13:27:47 | 13:29:30 | 1m42s | 0k | 7k | 72k | 740k | **820k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 13:30:02 | 13:30:33 | 0m30s | 0k | 1k | 40k | 201k | **243k** |
| ✅ integrate Waves | 🟢 haiku | 13:30:33 | 13:30:39 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K17 implementer | 🔵 sonnet | 13:30:39 | 13:32:23 | 1m43s | 0k | 6k | 67k | 653k | **727k** |
| ✅ integrate Waves | 🟢 haiku | 13:32:53 | 13:38:20 | 5m26s | 0k | 0k | 62k | 2k | **66k** |
| ✅ K18 implementer | 🔵 sonnet | 13:38:20 | 13:39:07 | 0m46s | 0k | 2k | 42k | 155k | **200k** |
| ✅ K19 implementer | 🔵 sonnet | 13:38:20 | 13:39:55 | 1m34s | 0k | 6k | 55k | 456k | **517k** |
| ✅ integrate Waves | 🟢 haiku | 13:39:56 | 13:44:02 | 4m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K20 doc-writer | 🟢 haiku | 13:44:02 | 13:47:37 | 3m35s | 0k | 42k | 160k | 2.70M | **2.90M** |
| ✅ integrate Waves | 🟢 haiku | 13:47:38 | 13:48:39 | 1m01s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 13:48:39 | 14:01:14 | 12m34s | 0k | 1k | 70k | 0k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 14:01:14 | 14:01:29 | 0m15s | 0k | 4k | 34k | 33k | **73k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 14:02:13 | 14:02:28 | 0m14s | 0k | 1k | 40k | 113k | **155k** |
| ✅ integrate Verify | 🟢 haiku | 14:02:29 | 14:02:40 | 0m10s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 2 | 🟢 haiku | 14:02:40 | 14:15:35 | 12m55s | 0k | 0k | 59k | 9k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 14:15:36 | 14:15:50 | 0m14s | 0k | 3k | 34k | 33k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 14:15:50 | 14:18:25 | 2m34s | 0k | 17k | 241k | 794k | **1.05M** |
| ✅ FIX-K15+K05+K07 implementer (fix) | 🔵 sonnet | 14:18:25 | 14:18:52 | 0m26s | 0k | 2k | 44k | 240k | **287k** |
| ✅ FIX-K14+K04 implementer (fix) | 🔵 sonnet | 14:18:26 | 14:18:43 | 0m16s | 0k | 1k | 44k | 119k | **164k** |
| ✅ K20 doc-writer (fix) | 🟢 haiku | 14:18:26 | 14:19:12 | 0m45s | 0k | 6k | 52k | 544k | **603k** |
| ✅ integrate Review | 🟢 haiku | 14:19:33 | 14:25:12 | 5m38s | 0k | 0k | 62k | 2k | **66k** |
| ✅ verifier after review 1 | 🟢 haiku | 14:25:12 | 14:41:42 | 16m30s | 0k | 0k | 69k | 0k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 14:41:42 | 14:41:55 | 0m12s | 0k | 2k | 37k | 30k | **70k** |
| ✅ reviewer round 2 | 🟣 opus | 14:41:55 | 14:42:55 | 0m59s | 0k | 6k | 81k | 225k | **312k** |
| ✅ events T3.07 | 🟢 haiku | 14:42:55 | 14:43:05 | 0m09s | 0k | 1k | 33k | 34k | **69k** |
| ✅ scribe T3.07 | 🟢 haiku | 14:43:05 | 14:43:30 | 0m24s | 0k | 5k | 48k | 170k | **224k** |
| ✅ explainer T3.07 | 🔵 sonnet | 14:43:05 | 14:44:21 | 1m15s | 0k | 12k | 73k | 344k | **430k** |
| ✅ docs check T3.07 1 | 🟢 haiku | 14:44:21 | 14:44:28 | 0m07s | 0k | 0k | 31k | 33k | **65k** |
| ✅ timings T3.07 | 🟢 haiku | 14:44:29 | 14:44:33 | 0m04s | 0k | 0k | 31k | 33k | **65k** |

### 4. ticket-run · 2026-12-16 15:11:39 to 15:36:21 · ⏱️ 24m41s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:11:39 | 15:12:29 | 0m50s | 4 |
| Waves | | | not run | 0 |
| Verify | 15:12:29 | 15:29:02 | 16m33s | 2 |
| Review | | | not run | 0 |
| Finish | 15:29:02 | 15:36:21 | 7m18s | 3 |

Tokens of this run: 0k · 13k · 376k · 231k · **621k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.07 | 🟢 haiku | 15:11:39 | 15:12:10 | 0m31s | 0k | 3k | 38k | 31k | **74k** |
| ✅ outline 1/3 T3.07 | 🟢 haiku | 15:12:10 | 15:12:25 | 0m14s | 0k | 1k | 32k | 33k | **66k** |
| ✅ outline 2/3 T3.07 | 🟢 haiku | 15:12:10 | 15:12:29 | 0m18s | 0k | 2k | 32k | 33k | **68k** |
| ✅ outline 3/3 T3.07 | 🟢 haiku | 15:12:10 | 15:12:23 | 0m12s | 0k | 1k | 32k | 33k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 15:12:29 | 15:28:42 | 16m13s | 0k | 0k | 69k | 0k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 15:28:43 | 15:29:02 | 0m19s | 0k | 3k | 37k | 30k | **71k** |
| ✅ events T3.07 | 🟢 haiku | 15:29:02 | 15:29:12 | 0m09s | 0k | 0k | 31k | 33k | **66k** |
| ✅ docs check T3.07 1 | 🟢 haiku | 15:29:12 | 15:29:22 | 0m10s | 0k | 0k | 31k | 33k | **65k** |
| ✅ integrator finish T3.07 | 🔵 sonnet | 15:29:23 | 15:36:21 | 6m57s | 0k | 0k | 72k | 0k | **72k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/module/spec/check/document/document.py` `tests/module/spec/check/document/test_document.py` | HTML comments are blanked before inline code is masked. A page that writes a lone `<!--` in inline code and has a `-->` further down loses all the text between them, headings included, and gets false "missing section" findings. Ignore comment markers that sit in inline code. |
| `src/hscaffold/module/spec/check/structure/link.py` `tests/module/spec/check/structure/test_link.py` | A target such as `a%00b.md` makes `Path.resolve` raise `ValueError`, and a very long file name can make `Path.exists` raise `OSError`. Either ends the run instead of giving a finding. Treat both as a target that does not exist. |
| `tests/module/spec/check/test_check.py` `tests/module/spec/check/helpers.py` | The flow is tested with a plain console only, so the `ProgressTracker` branches of `SpecCheck.read` (progress, and the FAILED end on an unreadable page) have no test. Add one interactive run that passes and one that meets an unreadable page. |
| `tests/module/spec/check/repository/test_repository.py` `tests/module/spec/check/repository/known-findings.yaml` | The list says a line goes once its page is fixed, but no test fails on an entry that matches nothing any more, so stale entries would hide a breach that comes back. Report stale entries, taking into account that a git-ignored file may exist on a laptop. |
| `src/hscaffold/module/spec/exception/spec_errors.py` `src/hscaffold/command/spec/check.py` | With `modules.specs` false the check does not run, yet it exits 1, the code of a breach, as `spec init` and `spec new` do. Ask the owner whether `spec check` should exit 2 there. |
| `tests/module/spec/check/test_speed.py` | The test fails above 15 s, the 50 percent margin of the Measure, and the evidence does not record the time taken. Print or record it, so that the person can compare it with the 10 s target. |
| `src/hscaffold/model/spec/README.md` | The links to the module/spec README start with `../../../module/`, which leads to `src/module/` instead of `src/hscaffold/module/`. Use `../../module/spec/README.md`. The fault was there before, and this ticket rewrote one of the lines. |
| `tests/module/spec/check/structure/test_navigation.py` | `test_an_empty_page_is_reported_at_line_1_and_does_not_end_the_check` (line 106) reads `in [item for item in found]`, a needless copy. Write `in found`, as the last assertion of the same test does. |
