# 🎫 T8.04: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)
- [📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)
- [📏 BR-F8-01](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)
- [📏 BR-F8-02: Verdicts come from deterministic scripts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)
- [🗃️ E-F8-03: Verdict](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)
- [🗃️ E-F8-02: Scenario](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md)
- [🗃️ E-F8-01: QA persona](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)
- [📜 D14: The QA fleet is a module built with Harness-Scaffold](../../specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md)
- [📜 D21: Harness-Scaffold's own code follows the source project's AGENT.md](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-19 18:29 | Plan written: 19 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-19 18:36 | Plan fixed: 19 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-19 18:40 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-21 12:03 | No task owned src/hscaffold/module/qa/runner/exception/qa_runner_errors.py: given to K10 | implementer | ➕ added |
| 2026-12-21 13:54 | No task owned tests/core/exception/test_catalog.py: given to K17 | implementer | ➕ added |
| 2026-12-21 14:00 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-21 14:00 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-21 14:00 | Wave 2: 3 blocking file(s) sent to their owners: tests/model/module/qa/runner/settings/test_settings.py, tests/model/module/qa/runner/run/record/test_record.py, tests/model/module/qa/runner/run/input/test_input.py | workers | 🔁 |
| 2026-12-21 14:00 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-21 14:00 | Wave 2: K09 blocked again, by tests/model/module/qa/runner/run/record/test_record.py with a new problem: its owner fixes it, one more retry | workflow | 🔁 |
| 2026-12-21 14:00 | Wave 2: 1 blocking file(s) sent to their owners: tests/model/module/qa/runner/run/record/test_record.py | workers | 🔁 |
| 2026-12-21 14:00 | Wave 2: 1 of 1 tasks done | workers | ✅ |
| 2026-12-21 14:00 | Integrate (Waves): hand-off of K10 refused as a whole, out of its scope: src/hscaffold/module/qa/runner/exception/qa_runner_errors.py | ticket_tree.py | ⛔ |
| 2026-12-21 14:00 | Integrate (Waves) | runner | ✅ 0 integrated, 1 blocked, not committed |
| 2026-12-21 14:00 | Wave 3: src/hscaffold/module/qa/runner/exception/qa_runner_errors.py blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-21 14:00 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-21 14:00 | Wave 4: 1 blocking file(s) sent to their owners: tests/e2e/qa/runner/container/test_container.py | workers | 🔁 |
| 2026-12-21 14:00 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-21 14:00 | Wave 4: 4 of 4 tasks done | workers | ✅ |
| 2026-12-21 14:00 | Wave 5: 2 blocking file(s) sent to their owners: tests/e2e/qa/runner/run/test_isolation.py, src/hscaffold/conf/app.yaml | workers | 🔁 |
| 2026-12-21 14:00 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-21 14:00 | Wave 5: 2 of 2 tasks done | workers | ✅ |
| 2026-12-21 14:00 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-21 14:00 | Wave 7: 2 of 2 tasks done | workers | ✅ |
| 2026-12-21 14:00 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-21 14:00 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-21 14:00 | Verify 2 | verifier | ❌ 1 failures |
| 2026-12-21 14:00 | Verify 2: failing files no task of the plan owns: tests/core/exception/test_catalog.py. K17 judges them (TKT-19) | workflow | ⚖️ |
| 2026-12-21 14:00 | Verify: tests/core/exception/test_catalog.py blocked K17 and no task owned it: given to K17, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-21 14:00 | Verify: 1 blocking file(s) sent to their owners: src/hscaffold/module/qa/runner/exception/qa_runner_errors.py | workers | 🔁 |
| 2026-12-21 14:00 | Verify 3 | verifier | ❌ 2 failures |
| 2026-12-21 14:00 | Stopped: checks failing. Open: onto develop src/hscaffold/model/module/qa/README.md: src/hscaffold/model/module/qa/README.md: origin/develop 57e6ad0cda3c changed this file too, and the ticket's change does not merge with it. CI builds the merge with develop and would refuse it.; onto develop src/hscaffold/module/qa/README.md: src/hscaffold/module/qa/README.md: origin/develop 57e6ad0cda3c changed this file too, and the ticket's change does not merge with it. CI builds the merge with develop and would refuse it. | workflow | ❌ |
| 2026-12-21 14:00 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T8.04 on feature/T8.04; /ticket-run T8.04 continues it | workflow | ⚠️ |
| 2026-12-21 14:34 | Fixer added src/hscaffold/module/qa/runner/container/network/__init__.py to K14 | implementer | ➕ added |
| 2026-12-21 14:34 | Fixer added src/hscaffold/module/qa/runner/container/network/factory/__init__.py to K14 | implementer | ➕ added |
| 2026-12-21 14:34 | Fixer added src/hscaffold/module/qa/runner/container/network/factory/factory.py to K14 | implementer | ➕ added |
| 2026-12-21 14:34 | Fixer added src/hscaffold/module/qa/runner/container/network/network.py to K14 | implementer | ➕ added |
| 2026-12-21 14:34 | Fixer added tests/e2e/qa/runner/run/failure/test_failure.py to K07 | test-writer | ➕ added |
| 2026-12-21 14:34 | Fixer added tests/e2e/qa/runner/run/network/test_network.py to K07 | test-writer | ➕ added |
| 2026-12-21 15:10 | develop moved: src/hscaffold/module/qa/README.md merged with it, both sides kept (L-126) | integrator | ✅ |
| 2026-12-21 15:10 | Verify 1 | verifier | ✅ passed |
| 2026-12-21 15:10 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 8 follow-ups |
| 2026-12-21 15:10 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-21 15:10 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 5 follow-ups |
| 2026-12-21 15:10 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-21 15:32 | Push approved after code review | 👤 person | 🟢 |
| 2026-12-21 15:56 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-21 15:56 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T8.04` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-19 17:58:11 |
| 🕒 Last activity | 2026-12-21 15:56:55 |
| ⏱️ **Overall ticket time** (first start to last activity) | **45h58m43s** |
| 🤖 Time with agents working (sum of runs) | 5h01m14s |
| ⏸️ Time between runs (approvals, fixes) | 40h57m28s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **29.94M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 88k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 135k | 2.30M | 4.60M | **7.03M** |
| 🔵 sonnet | 0k | 293k | 2.15M | 15.48M | **17.93M** |
| 🟣 opus | 0k | 206k | 458k | 4.31M | **4.97M** |
| **All models** | 1k | 634k | 4.90M | 24.40M | **29.94M** |

### 1. ticket-plan · 2026-12-19 17:58:11 to 18:36:32 · ⏱️ 38m20s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 17:58:11 | 18:02:53 | 4m41s | 3 |
| Check | 18:02:53 | 18:14:34 | 11m41s | 4 |
| Plan | 18:14:36 | 18:29:43 | 15m06s | 1 |
| Write | 18:29:43 | 18:36:32 | 6m48s | 5 |

Tokens of this run: 0k · 191k · 572k · 2.59M · **3.35M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T8.04 | 🟢 haiku | 17:58:11 | 17:58:18 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ claim T8.04 | 🟢 haiku | 17:58:20 | 17:59:21 | 1m01s | 0k | 0k | 32k | 34k | **66k** |
| ✅ ticket-writer T8.04 | 🔵 sonnet | 17:59:23 | 18:02:53 | 3m29s | 0k | 7k | 61k | 363k | **432k** |
| ✅ check TICKET.md T8.04 | 🟢 haiku | 18:02:53 | 18:12:53 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ check TICKET.md T8.04 | 🟢 haiku | 18:12:53 | 18:14:16 | 1m22s | 0k | 0k | 32k | 34k | **68k** |
| ✅ ticket-writer fix T8.04 | 🔵 sonnet | 18:14:17 | 18:14:27 | 0m09s | 0k | 1k | 36k | 81k | **119k** |
| ✅ check TICKET.md T8.04 | 🟢 haiku | 18:14:27 | 18:14:34 | 0m07s | 0k | 0k | 3k | 63k | **67k** |
| ✅ planner T8.04 | 🟣 opus | 18:14:36 | 18:29:43 | 15m06s | 0k | 119k | 147k | 1.64M | **1.91M** |
| ✅ plan.py write T8.04 | 🟢 haiku | 18:29:43 | 18:29:48 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T8.04 | 🟢 haiku | 18:29:49 | 18:29:57 | 0m08s | 0k | 1k | 33k | 35k | **70k** |
| ✅ planner fix T8.04 | 🟣 opus | 18:30:00 | 18:36:11 | 6m11s | 0k | 58k | 94k | 192k | **344k** |
| ✅ plan.py write fix T8.04 | 🟢 haiku | 18:36:11 | 18:36:16 | 0m04s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md fix T8.04 | 🟢 haiku | 18:36:17 | 18:36:32 | 0m14s | 0k | 1k | 33k | 35k | **69k** |

### 2. ticket-run · 2026-12-21 11:08:16 to 14:00:27 · ⏱️ 2h52m10s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 11:08:16 | 11:09:04 | 0m48s | 4 |
| Waves | 11:09:05 | 12:40:41 | 1h31m35s | 42 |
| Verify | 12:40:41 | 14:00:12 | 1h19m31s | 14 |
| Review | | | not run | 0 |
| Finish | 14:00:12 | 14:00:27 | 0m15s | 1 |

Tokens of this run: 0k · 313k · 2.93M · 14.95M · **18.20M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T8.04 | 🟢 haiku | 11:08:16 | 11:08:51 | 0m35s | 0k | 3k | 38k | 32k | **74k** |
| ✅ outline 1/3 T8.04 | 🟢 haiku | 11:08:51 | 11:09:01 | 0m09s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 2/3 T8.04 | 🟢 haiku | 11:08:51 | 11:09:01 | 0m10s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 3/3 T8.04 | 🟢 haiku | 11:08:51 | 11:09:04 | 0m13s | 0k | 1k | 33k | 34k | **69k** |
| ✅ K01 test-writer | 🔵 sonnet | 11:09:05 | 11:14:44 | 5m38s | 0k | 13k | 63k | 398k | **475k** |
| ✅ K02 test-writer | 🔵 sonnet | 11:09:06 | 11:14:23 | 5m16s | 0k | 4k | 48k | 252k | **305k** |
| ✅ K03 test-writer | 🔵 sonnet | 11:09:06 | 11:14:37 | 5m30s | 0k | 5k | 41k | 257k | **304k** |
| ✅ K04 test-writer | 🔵 sonnet | 11:09:07 | 11:14:22 | 5m15s | 0k | 5k | 40k | 248k | **295k** |
| ✅ K05 test-writer | 🔵 sonnet | 11:09:07 | 11:14:26 | 5m18s | 0k | 8k | 43k | 217k | **268k** |
| ✅ K06 test-writer | 🔵 sonnet | 11:09:08 | 11:14:21 | 5m12s | 0k | 5k | 41k | 208k | **255k** |
| ✅ K07 test-writer | 🔵 sonnet | 11:09:09 | 11:16:22 | 7m12s | 0k | 13k | 66k | 703k | **784k** |
| ❌ K08 test-writer | 🔵 sonnet | 11:09:09 | 11:14:54 | 5m44s | 0k | 9k | 58k | 457k | **526k** |
| ✅ K08 test-writer | 🔵 sonnet | 11:16:22 | 11:18:13 | 1m50s | 0k | 7k | 50k | 328k | **386k** |
| ✅ integrate Waves | 🟢 haiku | 11:18:13 | 11:18:27 | 0m14s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K09 implementer | 🔵 sonnet | 11:18:28 | 11:24:18 | 5m50s | 0k | 17k | 71k | 598k | **688k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 11:24:18 | 11:25:28 | 1m09s | 0k | 2k | 38k | 199k | **240k** |
| ✅ integrate Waves | 🟢 haiku | 11:25:28 | 11:25:38 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K09 implementer | 🔵 sonnet | 11:25:39 | 11:53:04 | 27m25s | 0k | 18k | 159k | 580k | **758k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 11:53:05 | 11:53:32 | 0m27s | 0k | 1k | 37k | 158k | **197k** |
| ✅ integrate Waves | 🟢 haiku | 11:53:32 | 11:53:43 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K09 implementer | 🔵 sonnet | 11:53:43 | 11:58:55 | 5m11s | 0k | 14k | 69k | 745k | **828k** |
| ✅ integrate Waves | 🟢 haiku | 11:58:56 | 11:59:06 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K10 implementer | 🔵 sonnet | 11:59:06 | 12:03:32 | 4m25s | 0k | 9k | 56k | 447k | **513k** |
| ✅ integrate Waves | 🟢 haiku | 12:03:32 | 12:03:44 | 0m11s | 0k | 0k | 32k | 34k | **67k** |
| ✅ adopt Wave 3 | 🟢 haiku | 12:03:44 | 12:03:55 | 0m11s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K10 implementer | 🔵 sonnet | 12:03:56 | 12:07:04 | 3m08s | 0k | 6k | 50k | 278k | **335k** |
| ✅ integrate Waves | 🟢 haiku | 12:07:04 | 12:07:14 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K11 implementer | 🔵 sonnet | 12:07:14 | 12:12:38 | 5m23s | 0k | 7k | 57k | 416k | **481k** |
| ✅ K12 implementer | 🔵 sonnet | 12:07:15 | 12:11:28 | 4m12s | 0k | 7k | 49k | 329k | **387k** |
| ✅ K13 implementer | 🔵 sonnet | 12:07:15 | 12:14:47 | 7m31s | 0k | 12k | 57k | 521k | **591k** |
| ❌ K14 implementer | 🔵 sonnet | 12:07:16 | 12:11:00 | 3m44s | 0k | 7k | 50k | 424k | **482k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 12:14:47 | 12:15:07 | 0m19s | 0k | 1k | 34k | 118k | **153k** |
| ✅ integrate Waves | 🟢 haiku | 12:15:07 | 12:15:16 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K14 implementer | 🔵 sonnet | 12:15:17 | 12:19:28 | 4m11s | 0k | 7k | 51k | 384k | **442k** |
| ✅ integrate Waves | 🟢 haiku | 12:19:28 | 12:19:39 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K15 implementer | 🔵 sonnet | 12:19:40 | 12:26:20 | 6m40s | 0k | 13k | 79k | 886k | **979k** |
| ✅ K16 implementer | 🔵 sonnet | 12:19:40 | 12:25:11 | 5m30s | 0k | 9k | 67k | 655k | **733k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 12:26:21 | 12:27:42 | 1m21s | 0k | 0k | 38k | 159k | **199k** |
| ✅ K10 implementer (fix) | 🔵 sonnet | 12:26:21 | 12:26:38 | 0m16s | 0k | 0k | 33k | 78k | **112k** |
| ✅ integrate Waves | 🟢 haiku | 12:27:42 | 12:27:53 | 0m11s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K15 implementer | 🔵 sonnet | 12:27:54 | 12:31:48 | 3m53s | 0k | 11k | 76k | 611k | **699k** |
| ✅ integrate Waves | 🟢 haiku | 12:31:48 | 12:33:49 | 2m01s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K17 implementer | 🔵 sonnet | 12:33:50 | 12:37:37 | 3m47s | 0k | 3k | 50k | 291k | **345k** |
| ✅ integrate Waves | 🟢 haiku | 12:37:37 | 12:37:48 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K18 doc-writer | 🟢 haiku | 12:37:49 | 12:40:30 | 2m41s | 0k | 23k | 115k | 1.60M | **1.74M** |
| ✅ K19 doc-writer | 🟢 haiku | 12:37:49 | 12:39:15 | 1m26s | 0k | 11k | 72k | 914k | **998k** |
| ✅ integrate Waves | 🟢 haiku | 12:40:30 | 12:40:41 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 12:40:41 | 13:17:12 | 36m31s | 0k | 1k | 71k | 0k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 13:17:12 | 13:17:34 | 0m21s | 0k | 6k | 37k | 34k | **77k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 13:17:35 | 13:17:58 | 0m22s | 0k | 1k | 39k | 80k | **121k** |
| ✅ integrate Verify | 🟢 haiku | 13:17:58 | 13:18:10 | 0m12s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 13:18:10 | 13:53:06 | 34m55s | 0k | 1k | 66k | 4k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 13:53:06 | 13:53:28 | 0m22s | 0k | 6k | 40k | 31k | **77k** |
| ❌ K17 implementer (fix) | 🔵 sonnet | 13:53:29 | 13:53:48 | 0m19s | 0k | 1k | 36k | 122k | **161k** |
| ✅ adopt Verify | 🟢 haiku | 13:53:49 | 13:54:03 | 0m14s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K10 implementer (fix) | 🔵 sonnet | 13:54:04 | 13:58:16 | 4m12s | 0k | 1k | 37k | 203k | **242k** |
| ✅ integrate Verify | 🟢 haiku | 13:58:16 | 13:58:26 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K17 implementer (fix) | 🔵 sonnet | 13:58:26 | 13:58:56 | 0m29s | 0k | 1k | 39k | 170k | **211k** |
| ✅ integrate Verify | 🟢 haiku | 13:58:56 | 13:59:06 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 3 | 🟢 haiku | 13:59:06 | 13:59:56 | 0m50s | 0k | 2k | 35k | 38k | **75k** |
| ✅ verdict page 0 | 🟢 haiku | 13:59:56 | 14:00:12 | 0m15s | 0k | 3k | 35k | 34k | **73k** |
| ✅ events T8.04 | 🟢 haiku | 14:00:12 | 14:00:27 | 0m15s | 0k | 4k | 38k | 36k | **79k** |

### 3. ticket-run · 2026-12-21 14:05:05 to 15:11:52 · ⏱️ 1h06m47s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:05:05 | 14:06:56 | 1m51s | 6 |
| Waves | | | not run | 0 |
| Verify | 14:06:56 | 14:19:22 | 12m26s | 2 |
| Review | 14:19:22 | 15:10:16 | 50m54s | 6 |
| Finish | 15:10:16 | 15:11:52 | 1m35s | 5 |

Tokens of this run: 0k · 112k · 1.03M · 6.50M · **7.64M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T8.04 | 🟢 haiku | 14:05:05 | 14:05:34 | 0m29s | 0k | 3k | 35k | 35k | **75k** |
| ✅ outline 1/3 T8.04 | 🟢 haiku | 14:05:34 | 14:05:41 | 0m07s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 2/3 T8.04 | 🟢 haiku | 14:05:34 | 14:05:42 | 0m08s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 3/3 T8.04 | 🟢 haiku | 14:05:34 | 14:05:44 | 0m10s | 0k | 1k | 33k | 34k | **69k** |
| ✅ integrator readmes T8.04 | 🔵 sonnet | 14:05:44 | 14:06:05 | 0m21s | 0k | 2k | 45k | 120k | **168k** |
| ✅ follow develop T8.04 | 🟢 haiku | 14:06:05 | 14:06:56 | 0m50s | 0k | 8k | 39k | 34k | **83k** |
| ✅ verifier round 1 | 🟢 haiku | 14:06:56 | 14:19:13 | 12m16s | 0k | 0k | 70k | 0k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 14:19:13 | 14:19:22 | 0m09s | 0k | 1k | 39k | 31k | **72k** |
| ✅ reviewer round 1 | 🟣 opus | 14:19:22 | 14:22:21 | 2m58s | 0k | 18k | 135k | 1.93M | **2.08M** |
| ✅ FIX-K15+K14+K13+K16+K10+K09+K06+K07+K08+K18+K11+K01 implementer (fix) | 🔵 sonnet | 14:22:21 | 14:34:07 | 11m45s | 0k | 34k | 125k | 3.01M | **3.17M** |
| ✅ integrate Review | 🟢 haiku | 14:34:07 | 14:34:25 | 0m18s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 14:34:25 | 15:08:18 | 33m53s | 0k | 0k | 60k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 15:08:18 | 15:08:38 | 0m19s | 0k | 5k | 36k | 34k | **76k** |
| ✅ reviewer round 2 | 🟣 opus | 15:08:38 | 15:10:16 | 1m38s | 0k | 10k | 80k | 548k | **639k** |
| ✅ events T8.04 | 🟢 haiku | 15:10:16 | 15:10:23 | 0m06s | 0k | 0k | 32k | 34k | **68k** |
| ✅ scribe T8.04 | 🟢 haiku | 15:10:23 | 15:10:53 | 0m30s | 0k | 7k | 51k | 173k | **232k** |
| ✅ explainer T8.04 | 🔵 sonnet | 15:10:23 | 15:11:40 | 1m17s | 0k | 12k | 75k | 334k | **421k** |
| ✅ docs check T8.04 1 | 🟢 haiku | 15:11:40 | 15:11:46 | 0m05s | 0k | 0k | 32k | 34k | **66k** |
| ✅ timings T8.04 | 🟢 haiku | 15:11:46 | 15:11:52 | 0m05s | 0k | 0k | 32k | 34k | **67k** |

### 4. ticket-run · 2026-12-21 15:32:59 to 15:56:55 · ⏱️ 23m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:32:59 | 15:33:40 | 0m41s | 4 |
| Waves | | | not run | 0 |
| Verify | 15:33:40 | 15:56:23 | 22m42s | 2 |
| Review | | | not run | 0 |
| Finish | 15:56:23 | 15:56:55 | 0m31s | 5 |

Tokens of this run: 0k · 17k · 371k · 356k · **744k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T8.04 | 🟢 haiku | 15:32:59 | 15:33:32 | 0m33s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/3 T8.04 | 🟢 haiku | 15:33:32 | 15:33:39 | 0m06s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 2/3 T8.04 | 🟢 haiku | 15:33:32 | 15:33:40 | 0m08s | 0k | 1k | 33k | 34k | **70k** |
| ✅ outline 3/3 T8.04 | 🟢 haiku | 15:33:32 | 15:33:40 | 0m07s | 0k | 1k | 33k | 34k | **70k** |
| ✅ verifier round 1 | 🟢 haiku | 15:33:40 | 15:56:05 | 22m24s | 0k | 0k | 63k | 9k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 15:56:05 | 15:56:23 | 0m18s | 0k | 5k | 36k | 34k | **77k** |
| ✅ events T8.04 | 🟢 haiku | 15:56:23 | 15:56:29 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T8.04 1 | 🟢 haiku | 15:56:29 | 15:56:34 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ explainer T8.04 (fix links) | 🔵 sonnet | 15:56:34 | 15:56:42 | 0m07s | 0k | 0k | 37k | 34k | **72k** |
| ✅ docs check T8.04 2 | 🟢 haiku | 15:56:42 | 15:56:50 | 0m08s | 0k | 0k | 3k | 63k | **67k** |
| 🔄 integrator finish T8.04 | 🔵 sonnet | 15:56:50 | 15:56:55 | 0m04s | 0k | 0k | 28k | 6k | **35k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/model/module/qa/runner/run/input/input.py tests/model/module/qa/runner/run/input/test_input.py | `release` only has to match `^\S+$` and it becomes the run folder name (`runs / '<release>-<key>-a<n>'`), so a release such as `../../x` writes outside the runs folder. Restrict `release` (and `build`) to a safe pattern with no path separator and no `..`. |
| src/hscaffold/module/qa/runner/doctor/doctor.py src/hscaffold/module/qa/runner/image/egress-allowlist.txt src/hscaffold/module/qa/README.md | The shipped allowlist holds comments only, so `hscaffold qa doctor` without `--allowlist` always exits 1 ('holds no host'). Either probe the product's address once `qa.target.url` exists, or say plainly in the help and the README that the doctor needs an allowlist with one host. |
| src/hscaffold/command/qa/qa.py tests/command/qa/test_qa.py | `QaCommand` now subclasses `LifecycleCommand` and its `callback()` returns the doctor's callback, which means nothing for a command group. Keep the group a plain registrar, or give it a callback of its own meaning. |
| src/hscaffold/module/qa/runner/export/export.py | An export target that already exists is refused with the reason `code-file`, which misleads the incident file. Use another reason or a plain error. Make `FILE_MODE` and the other modes `ClassVar[int]`. |
| src/hscaffold/module/qa/runner/egress/allowlist/allowlist.py src/hscaffold/module/qa/runner/egress/proxy/proxy.py | `allows()` reads and parses the allowlist file again on every proxied connection. Read it once, when the proxy initialises. An unreadable entry raised inside a connection task is also never reported. |
| src/hscaffold/module/qa/runner/run/ledger/ledger.py | A failed write raises `SEQaRunnerLedgerUnreadable` through a helper named `_unreadable`. Name the error and the helper for both directions, or add an unwritable error. |
| src/hscaffold/module/qa/runner/image/Dockerfile src/hscaffold/module/qa/README.md | Nothing builds `hscaffold-qa-runner:latest`, and the image has no entrypoint. Document how the image is built, or build it in `initialize`. |
| src/hscaffold/module/qa/runner/canary/canary.py | The canary always uses one fixed file name, so two runs on one code folder overwrite and remove each other's canary. Name it per run, or refuse to plant over an existing one. |
| src/hscaffold/module/qa/README.md | In 'How a run is isolated', step 2, two sentences were spliced: 'An aborted-env or aborted-isolation record is no duplicate: the next delivery starts a new attempt: nothing starts and the stored record is returned.' The last clause belongs to the duplicate case, so as written it says an aborted record starts nothing. Move 'nothing starts and the stored record is returned' back after 'the event is a duplicate'. Also rewrap the lines of step 6 that now run past 120 characters. |
| docs/tickets/T8.04/PROGRESS.md | Record as an assumption that a non-zero container exit, a network or proxy failure, and a run closed while still `running` are all stored as `aborted-env` with a `failure` sentence. UC-F8-03 names only `aborted` with its reason, and `aborted-env` only for an environment that does not answer. |
| src/hscaffold/module/qa/runner/container/network/network.py tests/e2e/qa/runner/run/network/test_network.py | The proxy binds to the gateway of the internal network on the host. That works on Linux rootful Docker and Podman. On Docker Desktop (VM) and rootless Podman (separate netns), the gateway is not a host address, so every run aborts as `aborted-env`. This is safe, since it fails closed, but the README should name these setups. A test against a real runtime, skipped when none is present, would show that the container reaches the gateway and nothing else. |
| src/hscaffold/module/qa/runner/container/network/network.py | _command does not kill the subprocess when wait_for times out, so it leaves a runtime process behind. Kill it and wait for it in the timeout path. The network name embeds the run ID, whose release part is `\S+`, so a release holding characters the runtime refuses in a network name (such as `+` or `/`) aborts the run. Sanitise the release part of the name. |
| src/hscaffold/module/qa/runner/doctor/doctor.py | The doctor always uses the fixed network name `<prefix>-doctor`. Two doctors running at once, or a network left behind by a killed doctor, make `network create` fail and the doctor report a failure. Add a unique suffix, or remove a stale network of that name first. |
