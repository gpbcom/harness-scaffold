# 🎫 T9.23: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)
- [📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)
- [📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)
- [📌 REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)
- [📝 UC-F5-01: Open a ticket from the roadmap](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
- [📝 UC-F5-06: Review a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [📝 UC-F5-04: Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📏 BR-F5-04: Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📝 UC-F7-06: Write the efficiency report of a phase](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)
- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
|---|---|---|---|
| 2026-12-31 00:54 | Plan written: 18 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-31 01:14 | No task owned tests/e2e/parity/progress/test_efficiency.py: given to K07 | test-writer | ➕ added |
| 2026-12-31 01:40 | No task owned tests/module/ticket/plan/planning/helpers.py: given to K12 | implementer | ➕ added |
| 2026-12-31 01:40 | No task owned tests/module/ticket/plan/planning/test_plan.py: given to K12 | implementer | ➕ added |
| 2026-12-31 01:40 | No task owned tests/module/ticket/plan/planning/test_refusal.py: given to K12 | implementer | ➕ added |
| 2026-12-31 05:00 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-31 05:00 | Wave 1: tests/e2e/parity/progress/test_efficiency.py blocked K07 and no task owned it: given to K07, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-31 05:00 | Wave 1: 1 problem(s) reported by finished tasks sent to their owners: tests/e2e/parity/progress/test_efficiency.py | workers | 🔁 |
| 2026-12-31 05:00 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-31 05:00 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-31 05:00 | Wave 2: tests/module/ticket/plan/planning/helpers.py blocked K12 and no task owned it: given to K12, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-31 05:00 | Wave 2: tests/module/ticket/plan/planning/test_plan.py blocked K12 and no task owned it: given to K12, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-31 05:00 | Wave 2: tests/module/ticket/plan/planning/test_refusal.py blocked K12 and no task owned it: given to K12, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-31 05:00 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-31 05:00 | Wave 2: 4 of 4 tasks done | workers | ✅ |
| 2026-12-31 05:00 | Wave 3: 4 of 4 tasks done | workers | ✅ |
| 2026-12-31 05:00 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-31 05:00 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-31 05:00 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-31 05:00 | FIX-tests/module/ticket/plan/planning/notify/test_notify.py: blocked only by its own files, counted as done | workers | ✅ |
| 2026-12-31 05:00 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-31 05:00 | Verify 2 | verifier | ❌ 1 failures |
| 2026-12-31 05:00 | Verify 3 | verifier | ❌ 1 failures |
| 2026-12-31 05:00 | Stopped: checks failing. Open: pytest tests/module/ticket/plan/planning/notify/test_notify.py: FAILED tests/module/ticket/plan/planning/notify/test_notify.py::TestTicketPlanningNotify::test_without_a_notify_section_no_program_runs - AssertionError: assert not True | workflow | ❌ |
| 2026-12-31 05:00 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T9.23 on feature/T9.23; /ticket-run T9.23 continues it | workflow | ⚠️ |
| 2026-12-31 06:10 | Verify 1 | verifier | ✅ passed |
| 2026-12-31 06:10 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 4 follow-ups |
| 2026-12-31 06:10 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-31 06:10 | Review fix 1: 1 README(s) the fixes changed pass readmes.py check | runner | ✅ |
| 2026-12-31 06:10 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2026-12-31 06:10 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-31 06:43 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-31 06:43 | Verify 1 (1 not applicable) | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.23` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-31 00:38:57 |
| 🕒 Last activity | 2026-12-31 06:43:29 |
| ⏱️ **Overall ticket time** (first start to last activity) | **6h04m31s** |
| 🤖 Time with agents working (sum of runs) | 5h53m23s |
| ⏸️ Time between runs (approvals, fixes) | 11m08s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **30.22M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 32k · 35k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 88k | 1.92M | 3.59M | **5.61M** |
| 🔵 sonnet | 0k | 224k | 1.97M | 14.16M | **16.36M** |
| 🟣 opus | 0k | 110k | 381k | 7.76M | **8.25M** |
| **All models** | 0k | 423k | 4.27M | 25.52M | **30.22M** |

### 1. ticket-plan · 2026-12-31 00:38:57 to 00:55:00 · ⏱️ 16m02s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 00:38:57 | 00:41:27 | 2m30s | 3 |
| Check | 00:41:29 | 00:41:36 | 0m07s | 1 |
| Plan | 00:41:36 | 00:54:39 | 13m02s | 1 |
| Write | 00:54:39 | 00:55:00 | 0m20s | 2 |

Tokens of this run: 0k · 104k · 493k · 6.16M · **6.75M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.23 | 🟢 haiku | 00:38:57 | 00:39:04 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ claim T9.23 | 🟢 haiku | 00:39:05 | 00:39:11 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ ticket-writer T9.23 | 🔵 sonnet | 00:39:17 | 00:41:27 | 2m10s | 0k | 14k | 151k | 1.38M | **1.54M** |
| ✅ check TICKET.md T9.23 | 🟢 haiku | 00:41:29 | 00:41:36 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T9.23 | 🟣 opus | 00:41:36 | 00:54:39 | 13m02s | 0k | 87k | 181k | 4.60M | **4.87M** |
| ✅ plan.py write T9.23 | 🟢 haiku | 00:54:39 | 00:54:43 | 0m03s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md T9.23 | 🟢 haiku | 00:54:44 | 00:55:00 | 0m15s | 0k | 1k | 33k | 34k | **69k** |

### 2. ticket-run · 2026-12-31 01:01:06 to 05:00:44 · ⏱️ 3h59m37s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 01:01:06 | 01:02:48 | 1m41s | 2 |
| Waves | 01:02:48 | 02:15:10 | 1h12m21s | 25 |
| Verify | 02:15:12 | 05:00:33 | 2h45m20s | 10 |
| Review | | | not run | 0 |
| Finish | 05:00:33 | 05:00:44 | 0m11s | 1 |

Tokens of this run: 0k · 242k · 2.59M · 14.31M · **17.13M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.23 | 🟢 haiku | 01:01:06 | 01:01:55 | 0m48s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/1 T9.23 | 🟢 haiku | 01:01:55 | 01:02:48 | 0m52s | 0k | 2k | 33k | 34k | **70k** |
| ✅ K01 test-writer | 🔵 sonnet | 01:02:48 | 01:04:13 | 1m24s | 0k | 4k | 44k | 221k | **270k** |
| ✅ K02 test-writer | 🔵 sonnet | 01:02:49 | 01:03:37 | 0m47s | 0k | 3k | 39k | 163k | **206k** |
| ✅ K03 test-writer | 🔵 sonnet | 01:02:50 | 01:03:33 | 0m43s | 0k | 5k | 45k | 179k | **230k** |
| ✅ K04 test-writer | 🔵 sonnet | 01:02:51 | 01:08:30 | 5m39s | 0k | 23k | 128k | 1.00M | **1.16M** |
| ✅ K05 test-writer | 🔵 sonnet | 01:02:51 | 01:14:13 | 11m21s | 0k | 14k | 105k | 834k | **954k** |
| ✅ K06 test-writer | 🔵 sonnet | 01:02:52 | 01:09:46 | 6m54s | 0k | 13k | 110k | 885k | **1.01M** |
| ✅ K07 test-writer | 🔵 sonnet | 01:02:53 | 01:13:42 | 10m48s | 0k | 21k | 139k | 1.27M | **1.43M** |
| ✅ K08 test-writer | 🔵 sonnet | 01:02:54 | 01:08:23 | 5m29s | 0k | 9k | 66k | 268k | **345k** |
| ✅ integrate Waves | 🟢 haiku | 01:14:17 | 01:14:32 | 0m15s | 0k | 0k | 32k | 34k | **67k** |
| ✅ blocker claims Wave 1 | 🟢 haiku | 01:14:33 | 01:14:39 | 0m05s | 0k | 1k | 33k | 35k | **69k** |
| ✅ adopt Wave 1 | 🟢 haiku | 01:14:39 | 01:14:53 | 0m13s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 01:14:55 | 01:16:00 | 1m05s | 0k | 4k | 69k | 331k | **405k** |
| ✅ integrate Waves | 🟢 haiku | 01:16:06 | 01:16:12 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K09 implementer | 🔵 sonnet | 01:16:14 | 01:29:37 | 13m23s | 0k | 4k | 50k | 238k | **293k** |
| ✅ K10 implementer | 🔵 sonnet | 01:16:15 | 01:26:42 | 10m27s | 0k | 2k | 46k | 222k | **271k** |
| ✅ K11 implementer | 🔵 sonnet | 01:16:16 | 01:26:32 | 10m16s | 0k | 4k | 51k | 233k | **290k** |
| ❌ K12 implementer | 🔵 sonnet | 01:16:17 | 01:34:12 | 17m54s | 0k | 23k | 135k | 1.57M | **1.73M** |
| ✅ blocker claims Wave 2 | 🟢 haiku | 01:39:54 | 01:40:01 | 0m06s | 0k | 1k | 34k | 35k | **71k** |
| ✅ adopt Wave 2 | 🟢 haiku | 01:40:02 | 01:40:12 | 0m10s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K12 implementer | 🔵 sonnet | 01:40:14 | 01:53:52 | 13m38s | 0k | 10k | 100k | 1.32M | **1.43M** |
| ✅ integrate Waves | 🟢 haiku | 01:53:52 | 01:55:18 | 1m26s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K13 implementer | 🔵 sonnet | 01:55:21 | 02:11:18 | 15m56s | 0k | 4k | 61k | 309k | **375k** |
| ✅ K14 implementer | 🔵 sonnet | 01:55:22 | 02:08:24 | 13m01s | 0k | 10k | 90k | 521k | **621k** |
| ✅ K15 implementer | 🔵 sonnet | 01:55:24 | 02:13:37 | 18m12s | 0k | 10k | 85k | 529k | **625k** |
| ✅ K16 implementer | 🔵 sonnet | 01:55:25 | 02:11:01 | 15m35s | 0k | 8k | 75k | 695k | **779k** |
| ✅ integrate Waves | 🟢 haiku | 02:13:37 | 02:13:54 | 0m16s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K17 doc-writer | 🟢 haiku | 02:13:57 | 02:14:54 | 0m57s | 0k | 9k | 131k | 1.01M | **1.15M** |
| ✅ K18 doc-writer | 🟢 haiku | 02:13:57 | 02:15:03 | 1m05s | 0k | 9k | 70k | 890k | **970k** |
| ✅ integrate Waves | 🟢 haiku | 02:15:04 | 02:15:10 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 02:15:12 | 02:59:15 | 44m03s | 0k | 0k | 73k | 0k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 02:59:16 | 02:59:27 | 0m11s | 0k | 3k | 34k | 34k | **72k** |
| ❌ FIX-tests/module/ticket/plan/planning/notify/test_notify.py test-writer (fix) | 🔵 sonnet | 02:59:28 | 03:00:49 | 1m20s | 0k | 7k | 78k | 584k | **670k** |
| ✅ integrate Verify | 🟢 haiku | 03:00:49 | 03:00:57 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 03:00:58 | 03:50:51 | 49m53s | 0k | 1k | 65k | 9k | **76k** |
| ✅ verdict page 0 | 🟢 haiku | 03:50:52 | 03:51:05 | 0m13s | 0k | 3k | 34k | 34k | **73k** |
| ❌ FIX-tests/module/ticket/plan/planning/notify/test_notify.py test-writer (fix) | 🔵 sonnet | 03:51:06 | 03:52:32 | 1m25s | 0k | 5k | 71k | 420k | **497k** |
| ✅ integrate Verify | 🟢 haiku | 03:52:33 | 03:52:40 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 3 | 🟢 haiku | 03:52:40 | 05:00:20 | 1h07m39s | 0k | 1k | 70k | 4k | **76k** |
| ✅ verdict page 0 | 🟢 haiku | 05:00:20 | 05:00:33 | 0m12s | 0k | 3k | 37k | 31k | **72k** |
| ✅ events T9.23 | 🟢 haiku | 05:00:33 | 05:00:44 | 0m11s | 0k | 3k | 36k | 36k | **75k** |

### 3. ticket-run · 2026-12-31 05:03:43 to 06:12:19 · ⏱️ 1h08m36s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 05:03:43 | 05:04:26 | 0m42s | 2 |
| Waves | | | not run | 0 |
| Verify | 05:04:26 | 05:35:11 | 30m44s | 2 |
| Review | 05:35:11 | 06:10:14 | 35m03s | 8 |
| Finish | 06:10:14 | 06:12:19 | 2m04s | 5 |

Tokens of this run: 0k · 65k · 924k · 4.89M · **5.88M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.23 | 🟢 haiku | 05:03:43 | 05:04:13 | 0m30s | 0k | 3k | 36k | 35k | **76k** |
| ✅ outline 1/1 T9.23 | 🟢 haiku | 05:04:13 | 05:04:26 | 0m12s | 0k | 3k | 34k | 34k | **72k** |
| ✅ verifier round 1 | 🟢 haiku | 05:04:26 | 05:35:00 | 30m33s | 0k | 0k | 61k | 9k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 05:35:02 | 05:35:11 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 05:35:11 | 05:38:45 | 3m34s | 0k | 19k | 150k | 2.90M | **3.07M** |
| ✅ K17 doc-writer (fix) | 🟢 haiku | 05:38:46 | 05:39:09 | 0m22s | 0k | 2k | 41k | 216k | **260k** |
| ✅ integrate Review | 🟢 haiku | 05:39:09 | 05:39:14 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ READMEs of review fix 1 | 🟢 haiku | 05:39:15 | 05:39:25 | 0m09s | 0k | 2k | 34k | 34k | **72k** |
| ✅ readmes.py check after review fix 1 | 🟢 haiku | 05:39:25 | 05:39:29 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 05:39:30 | 06:09:21 | 29m51s | 0k | 0k | 61k | 9k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 06:09:23 | 06:09:32 | 0m09s | 0k | 2k | 33k | 34k | **69k** |
| ✅ reviewer round 2 | 🟣 opus | 06:09:33 | 06:10:14 | 0m41s | 0k | 3k | 50k | 256k | **310k** |
| ✅ events T9.23 | 🟢 haiku | 06:10:14 | 06:10:20 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ scribe T9.23 | 🟢 haiku | 06:10:21 | 06:10:43 | 0m21s | 0k | 4k | 45k | 160k | **210k** |
| ✅ explainer T9.23 | 🔵 sonnet | 06:10:21 | 06:12:11 | 1m49s | 0k | 17k | 181k | 987k | **1.19M** |
| ✅ docs check T9.23 1 | 🟢 haiku | 06:12:11 | 06:12:15 | 0m03s | 0k | 0k | 31k | 34k | **66k** |
| ✅ timings T9.23 | 🟢 haiku | 06:12:16 | 06:12:19 | 0m03s | 0k | 0k | 31k | 34k | **66k** |

### 4. ticket-run · 2026-12-31 06:14:22 to 06:43:29 · ⏱️ 29m07s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 06:14:22 | 06:15:03 | 0m41s | 2 |
| Waves | | | not run | 0 |
| Verify | 06:15:03 | 06:43:07 | 28m03s | 2 |
| Review | | | not run | 0 |
| Finish | 06:43:07 | 06:43:29 | 0m22s | 3 |

Tokens of this run: 0k · 10k · 270k · 171k · **452k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.23 | 🟢 haiku | 06:14:22 | 06:14:51 | 0m29s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/1 T9.23 | 🟢 haiku | 06:14:52 | 06:15:03 | 0m11s | 0k | 3k | 33k | 34k | **70k** |
| ✅ verifier round 1 | 🟢 haiku | 06:15:03 | 06:42:55 | 27m52s | 0k | 0k | 69k | 0k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 06:42:56 | 06:43:07 | 0m10s | 0k | 2k | 33k | 34k | **69k** |
| ✅ events T9.23 | 🟢 haiku | 06:43:07 | 06:43:19 | 0m11s | 0k | 0k | 31k | 34k | **66k** |
| ✅ docs check T9.23 1 | 🟢 haiku | 06:43:21 | 06:43:26 | 0m04s | 0k | 0k | 31k | 34k | **66k** |
| 🔄 integrator finish T9.23 | 🔵 sonnet | 06:43:27 | 06:43:29 | 0m02s | 0k | 0k | 34k | 0k | **34k** |
<!-- /timings -->
