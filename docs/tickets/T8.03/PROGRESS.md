# 🎫 T8.03: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F8-02](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md)
- [🗃️ E-F8-02](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md)
- [🗃️ E-F8-01: QA persona](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)
- [📏 BR-F8-03: Every bug cites the specification it contradicts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
- [📏 BR-F8-01: The fleet never sees the code](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)
- [📏 BR-F8-02: Verdicts come from deterministic scripts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)
- [📏 BR-F4-04: Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [📜 D14: The QA fleet is a module built with Harness-Scaffold](../../specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md)
- [📜 D21: Harness-Scaffold's own code follows the source project's AGENT.md](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-19 18:26 | Plan written: 18 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-19 18:32 | Plan fixed: 19 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-19 18:40 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-19 22:34 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-19 22:34 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-19 22:34 | Wave 2: 2 blocking file(s) sent to their owners: tests/model/module/qa/release/delta/test_delta.py, tests/module/qa/scenario/store/test_store.py | workers | 🔁 |
| 2026-12-19 22:34 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-19 22:34 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-19 22:34 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-19 22:34 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-19 22:34 | Wave 3: 5 of 5 tasks done | workers | ✅ |
| 2026-12-19 22:34 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-19 22:34 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 22:34 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 22:34 | Verify 1 | verifier | ❌ 7 failures |
| 2026-12-19 22:34 | Integrate (Verify) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-19 22:34 | Verify 2 | verifier | ✅ passed |
| 2026-12-19 22:34 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 4 follow-ups |
| 2026-12-19 22:34 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 22:34 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 2 follow-ups |
| 2026-12-19 22:34 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-21 09:00 | The person reviewed the code and approved the push | 👤 person | 🟢 |
| 2026-12-21 09:45 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-21 09:45 | Verify 1 | verifier | ✅ passed |
| 2026-12-21 11:46 | The READMEs of model/module/qa and module/qa merged with develop by hand, both sides kept (finish refused them, L-126 covers only the gate) | 🤖 main session | 🟢 |
| 2026-12-21 11:59 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-21 11:59 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T8.03` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-19 17:58:11 |
| 🕒 Last activity | 2026-12-21 12:00:06 |
| ⏱️ **Overall ticket time** (first start to last activity) | **42h01m54s** |
| 🤖 Time with agents working (sum of runs) | 7h20m45s |
| ⏸️ Time between runs (approvals, fixes) | 34h41m08s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **22.06M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 76k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 96k | 2.11M | 3.39M | **5.59M** |
| 🔵 sonnet | 0k | 174k | 1.98M | 8.87M | **11.02M** |
| 🟣 opus | 0k | 163k | 422k | 4.85M | **5.44M** |
| **All models** | 0k | 433k | 4.51M | 17.11M | **22.06M** |

### 1. ticket-plan · 2026-12-19 17:58:11 to 18:32:10 · ⏱️ 33m58s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 17:58:11 | 18:01:56 | 3m45s | 3 |
| Check | 18:01:57 | 18:04:48 | 2m51s | 3 |
| Plan | 18:04:49 | 18:25:43 | 20m53s | 1 |
| Write | 18:25:43 | 18:32:10 | 6m26s | 6 |

Tokens of this run: 0k · 159k · 650k · 3.95M · **4.76M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T8.03 | 🟢 haiku | 17:58:11 | 17:58:19 | 0m07s | 0k | 0k | 31k | 34k | **66k** |
| ✅ claim T8.03 | 🟢 haiku | 17:58:20 | 18:00:22 | 2m01s | 0k | 0k | 32k | 34k | **66k** |
| ✅ ticket-writer T8.03 | 🔵 sonnet | 18:00:23 | 18:01:56 | 1m33s | 0k | 7k | 63k | 373k | **444k** |
| ✅ check TICKET.md T8.03 | 🟢 haiku | 18:01:57 | 18:02:22 | 0m24s | 0k | 0k | 32k | 34k | **67k** |
| ✅ ticket-writer fix T8.03 | 🔵 sonnet | 18:02:22 | 18:04:21 | 1m58s | 0k | 0k | 34k | 78k | **113k** |
| ✅ check TICKET.md T8.03 | 🟢 haiku | 18:04:22 | 18:04:48 | 0m26s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T8.03 | 🟣 opus | 18:04:49 | 18:25:43 | 20m53s | 0k | 98k | 176k | 2.77M | **3.04M** |
| ✅ plan.py write T8.03 | 🟢 haiku | 18:25:43 | 18:26:17 | 0m33s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T8.03 | 🟢 haiku | 18:26:18 | 18:26:26 | 0m07s | 0k | 1k | 33k | 35k | **70k** |
| ✅ check PLAN.md T8.03 | 🟢 haiku | 18:26:29 | 18:26:36 | 0m07s | 0k | 1k | 33k | 35k | **70k** |
| ✅ planner fix T8.03 | 🟣 opus | 18:26:37 | 18:31:44 | 5m06s | 0k | 46k | 81k | 418k | **546k** |
| ✅ plan.py write fix T8.03 | 🟢 haiku | 18:31:44 | 18:31:53 | 0m09s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md fix T8.03 | 🟢 haiku | 18:31:56 | 18:32:10 | 0m14s | 0k | 1k | 33k | 35k | **69k** |

### 2. ticket-run · 2026-12-19 18:40:52 to 22:35:48 · ⏱️ 3h54m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 18:40:52 | 18:49:42 | 8m49s | 4 |
| Waves | 18:49:43 | 20:30:40 | 1h40m56s | 28 |
| Verify | 20:30:41 | 20:57:00 | 26m19s | 9 |
| Review | 20:57:01 | 22:34:08 | 1h37m07s | 6 |
| Finish | 22:34:08 | 22:35:48 | 1m39s | 5 |

Tokens of this run: 0k · 243k · 2.65M · 12.24M · **15.14M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T8.03 | 🟢 haiku | 18:40:52 | 18:42:16 | 1m23s | 0k | 3k | 36k | 36k | **75k** |
| ✅ outline 1/3 T8.03 | 🟢 haiku | 18:42:16 | 18:46:58 | 4m41s | 0k | 1k | 33k | 35k | **69k** |
| ✅ outline 2/3 T8.03 | 🟢 haiku | 18:42:16 | 18:49:42 | 7m26s | 0k | 1k | 33k | 35k | **70k** |
| ✅ outline 3/3 T8.03 | 🟢 haiku | 18:42:16 | 18:45:01 | 2m45s | 0k | 1k | 33k | 35k | **69k** |
| ✅ K01 test-writer | 🔵 sonnet | 18:49:43 | 18:51:07 | 1m24s | 0k | 4k | 44k | 170k | **220k** |
| ✅ K02 test-writer | 🔵 sonnet | 18:49:43 | 18:55:26 | 5m42s | 0k | 13k | 54k | 294k | **362k** |
| ✅ K03 test-writer | 🔵 sonnet | 18:49:44 | 18:54:17 | 4m33s | 0k | 2k | 36k | 122k | **160k** |
| ✅ K04 test-writer | 🔵 sonnet | 18:49:44 | 18:50:28 | 0m44s | 0k | 4k | 41k | 250k | **297k** |
| ✅ K05 test-writer | 🔵 sonnet | 18:49:44 | 18:51:08 | 1m23s | 0k | 6k | 50k | 335k | **392k** |
| ✅ K06 test-writer | 🔵 sonnet | 18:49:45 | 18:50:38 | 0m53s | 0k | 5k | 48k | 177k | **232k** |
| ✅ K07 test-writer | 🔵 sonnet | 18:49:45 | 18:52:43 | 2m57s | 0k | 7k | 56k | 508k | **573k** |
| ✅ K08 test-writer | 🔵 sonnet | 18:49:46 | 18:55:51 | 6m04s | 0k | 23k | 91k | 849k | **963k** |
| ✅ integrate Waves | 🟢 haiku | 18:55:53 | 18:56:15 | 0m21s | 0k | 0k | 33k | 35k | **69k** |
| ❌ K09 implementer | 🔵 sonnet | 18:56:17 | 18:57:42 | 1m25s | 0k | 5k | 47k | 282k | **335k** |
| ✅ K10 implementer | 🔵 sonnet | 18:56:17 | 18:59:56 | 3m38s | 0k | 14k | 67k | 572k | **655k** |
| ✅ K11 implementer | 🔵 sonnet | 18:56:18 | 19:00:09 | 3m51s | 0k | 3k | 40k | 256k | **300k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 19:02:23 | 19:02:51 | 0m27s | 0k | 0k | 35k | 82k | **119k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 19:02:24 | 19:03:29 | 1m05s | 0k | 1k | 38k | 170k | **210k** |
| ✅ integrate Waves | 🟢 haiku | 19:03:33 | 19:03:43 | 0m10s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K09 implementer | 🔵 sonnet | 19:03:45 | 19:05:16 | 1m31s | 0k | 4k | 46k | 275k | **326k** |
| ✅ integrate Waves | 🟢 haiku | 19:06:53 | 19:30:54 | 24m00s | 0k | 0k | 63k | 6k | **70k** |
| ✅ K12 implementer | 🔵 sonnet | 19:30:55 | 19:32:30 | 1m34s | 0k | 3k | 40k | 254k | **298k** |
| ✅ K13 implementer | 🔵 sonnet | 19:30:55 | 19:32:45 | 1m49s | 0k | 6k | 52k | 341k | **400k** |
| ✅ K14 implementer | 🔵 sonnet | 19:30:56 | 19:43:31 | 12m35s | 0k | 6k | 53k | 302k | **362k** |
| ✅ K15 implementer | 🔵 sonnet | 19:30:56 | 19:33:39 | 2m42s | 0k | 7k | 59k | 418k | **485k** |
| ✅ K17 doc-writer | 🟢 haiku | 19:30:57 | 19:33:47 | 2m50s | 0k | 10k | 76k | 649k | **736k** |
| ✅ integrate Waves | 🟢 haiku | 19:43:31 | 20:04:05 | 20m33s | 0k | 0k | 63k | 6k | **69k** |
| ✅ K16 implementer | 🔵 sonnet | 20:04:07 | 20:07:39 | 3m32s | 0k | 15k | 82k | 852k | **950k** |
| ✅ K19 doc-writer | 🟢 haiku | 20:04:07 | 20:04:59 | 0m51s | 0k | 4k | 50k | 288k | **343k** |
| ✅ integrate Waves | 🟢 haiku | 20:08:52 | 20:28:37 | 19m45s | 0k | 0k | 62k | 6k | **69k** |
| ✅ K18 doc-writer | 🟢 haiku | 20:28:39 | 20:30:20 | 1m41s | 0k | 9k | 67k | 586k | **664k** |
| ✅ integrate Waves | 🟢 haiku | 20:30:22 | 20:30:40 | 0m17s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 20:30:41 | 20:41:21 | 10m39s | 0k | 3k | 82k | 216k | **301k** |
| ✅ verdict page 0 | 🟢 haiku | 20:41:21 | 20:41:43 | 0m21s | 0k | 5k | 42k | 35k | **83k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 20:41:43 | 20:44:56 | 3m12s | 0k | 2k | 44k | 178k | **225k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 20:41:44 | 20:43:27 | 1m42s | 0k | 2k | 43k | 215k | **262k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 20:41:44 | 20:43:26 | 1m42s | 0k | 1k | 40k | 129k | **171k** |
| ✅ K08 test-writer (fix) | 🔵 sonnet | 20:41:45 | 20:44:54 | 3m09s | 0k | 1k | 37k | 123k | **161k** |
| ✅ integrate Verify | 🟢 haiku | 20:44:56 | 20:45:13 | 0m16s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 2 | 🟢 haiku | 20:45:15 | 20:56:39 | 11m24s | 0k | 0k | 67k | 4k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 20:56:42 | 20:57:00 | 0m18s | 0k | 4k | 39k | 32k | **76k** |
| ✅ reviewer round 1 | 🟣 opus | 20:57:01 | 20:59:02 | 2m00s | 0k | 12k | 100k | 1.27M | **1.39M** |
| ✅ FIX-K15+K16+K07+K08 implementer (fix) | 🔵 sonnet | 20:59:02 | 21:08:24 | 9m21s | 0k | 7k | 73k | 731k | **812k** |
| ✅ integrate Review | 🟢 haiku | 21:08:24 | 21:36:36 | 28m11s | 0k | 0k | 62k | 6k | **69k** |
| ✅ verifier after review 1 | 🟢 haiku | 21:36:37 | 22:32:57 | 56m20s | 0k | 0k | 66k | 9k | **76k** |
| ✅ verdict page 0 | 🟢 haiku | 22:32:58 | 22:33:17 | 0m18s | 0k | 4k | 37k | 35k | **77k** |
| ✅ reviewer round 2 | 🟣 opus | 22:33:17 | 22:34:08 | 0m51s | 0k | 5k | 63k | 396k | **464k** |
| ✅ events T8.03 | 🟢 haiku | 22:34:08 | 22:34:18 | 0m09s | 0k | 2k | 35k | 36k | **74k** |
| ✅ scribe T8.03 | 🟢 haiku | 22:34:18 | 22:34:40 | 0m22s | 0k | 4k | 41k | 172k | **219k** |
| ✅ explainer T8.03 | 🔵 sonnet | 22:34:18 | 22:35:24 | 1m05s | 0k | 8k | 66k | 226k | **301k** |
| ✅ docs check T8.03 1 | 🟢 haiku | 22:35:24 | 22:35:39 | 0m15s | 0k | 0k | 33k | 35k | **69k** |
| ✅ timings T8.03 | 🟢 haiku | 22:35:41 | 22:35:48 | 0m06s | 0k | 0k | 33k | 35k | **69k** |

### 3. ticket-run · 2026-12-21 09:00:53 to 11:38:43 · ⏱️ 2h37m49s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 09:00:53 | 09:06:50 | 5m56s | 4 |
| Waves | | | not run | 0 |
| Verify | 09:06:50 | 09:45:37 | 38m47s | 2 |
| Review | | | not run | 0 |
| Finish | 09:45:37 | 11:38:43 | 1h53m05s | 5 |

Tokens of this run: 0k · 18k · 832k · 574k · **1.43M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T8.03 | 🟢 haiku | 09:00:53 | 09:03:12 | 2m19s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T8.03 | 🟢 haiku | 09:03:12 | 09:03:34 | 0m22s | 0k | 1k | 33k | 35k | **69k** |
| ✅ outline 2/3 T8.03 | 🟢 haiku | 09:03:12 | 09:03:28 | 0m15s | 0k | 1k | 33k | 35k | **70k** |
| ✅ outline 3/3 T8.03 | 🟢 haiku | 09:03:12 | 09:06:50 | 3m37s | 0k | 1k | 33k | 35k | **70k** |
| ✅ verifier round 1 | 🟢 haiku | 09:06:50 | 09:45:18 | 38m27s | 0k | 0k | 67k | 9k | **77k** |
| ✅ verdict page 0 | 🟢 haiku | 09:45:18 | 09:45:37 | 0m19s | 0k | 4k | 36k | 35k | **76k** |
| ✅ events T8.03 | 🟢 haiku | 09:45:37 | 09:45:47 | 0m09s | 0k | 0k | 33k | 35k | **69k** |
| ✅ docs check T8.03 1 | 🟢 haiku | 09:45:47 | 09:45:54 | 0m07s | 0k | 0k | 33k | 35k | **68k** |
| ✅ explainer T8.03 (fix links) | 🔵 sonnet | 09:45:54 | 09:46:06 | 0m11s | 0k | 0k | 33k | 40k | **73k** |
| ✅ docs check T8.03 2 | 🟢 haiku | 09:46:06 | 09:46:15 | 0m09s | 0k | 0k | 3k | 64k | **68k** |
| ✅ integrator finish T8.03 | 🔵 sonnet | 09:46:15 | 11:38:43 | 1h52m27s | 0k | 3k | 488k | 211k | **703k** |

### 4. ticket-run · 2026-12-21 11:46:03 to 12:00:06 · ⏱️ 14m02s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 11:46:03 | 11:46:45 | 0m41s | 4 |
| Waves | | | not run | 0 |
| Verify | 11:46:45 | 11:59:27 | 12m41s | 2 |
| Review | | | not run | 0 |
| Finish | 11:59:27 | 12:00:06 | 0m38s | 5 |

Tokens of this run: 0k · 11k · 372k · 346k · **731k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T8.03 | 🟢 haiku | 11:46:03 | 11:46:36 | 0m32s | 0k | 3k | 38k | 32k | **75k** |
| ✅ outline 1/3 T8.03 | 🟢 haiku | 11:46:36 | 11:46:44 | 0m07s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 2/3 T8.03 | 🟢 haiku | 11:46:36 | 11:46:45 | 0m08s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 3/3 T8.03 | 🟢 haiku | 11:46:36 | 11:46:44 | 0m08s | 0k | 1k | 32k | 34k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 11:46:45 | 11:59:16 | 12m31s | 0k | 0k | 65k | 4k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 11:59:16 | 11:59:27 | 0m10s | 0k | 1k | 35k | 34k | **71k** |
| ✅ events T8.03 | 🟢 haiku | 11:59:27 | 11:59:36 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T8.03 1 | 🟢 haiku | 11:59:36 | 11:59:47 | 0m10s | 0k | 0k | 32k | 34k | **66k** |
| ✅ explainer T8.03 (fix links) | 🔵 sonnet | 11:59:47 | 11:59:55 | 0m08s | 0k | 0k | 32k | 39k | **72k** |
| ✅ docs check T8.03 2 | 🟢 haiku | 11:59:55 | 12:00:04 | 0m08s | 0k | 0k | 3k | 63k | **66k** |
| 🔄 integrator finish T8.03 | 🔵 sonnet | 12:00:04 | 12:00:06 | 0m02s | 0k | 0k | 34k | 0k | **34k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/module/qa/README.md` | The T8.03 row says "Built, its tests and the command to come", but the tests ship with this ticket: say "Built, the command to come". Step 2 says the agent sees "the personas that cite it", but `ScenarioPersonas.for_item` offers every persona when none cites the item: say so. |
| `src/hscaffold/module/qa/scenario/run/run.py`, `docs/tickets/T8.03/IMPLEMENTATION.md` | The run makes one agent call per specification item, and the agent finds the rules itself. The use case says one call per rule. The engine cannot know the rules before an agent reads the text, so the choice holds, but record it as a decision or assumption in IMPLEMENTATION.md and PROGRESS.md. |
| `src/hscaffold/module/qa/scenario/run/run.py`, `src/hscaffold/module/qa/scenario/store/store.py` | A second compile of the same release that gives fewer scenarios for an item leaves the earlier `SC-<release>-<id>-NN.yaml` files in the release folder. A failed item or a different answer can cause this. The folder then holds scenarios that are not in `compilation.written`. Consider removing a changed item's stale files of the current release before writing. |
| `src/hscaffold/module/qa/scenario/run/run.py` | `_kept` reads the previous release's scenarios with the current `known_ids`. If a previous scenario cites a specification ID that no longer exists, the read raises SEQaContractInvalid and stops the run. Read with `known_ids=None` (unchecked), or skip those scenarios with a WARNING. |
| `tests/module/qa/scenario/run/run/test_answer.py` | The new full-flow test finds the template's key list by matching the line that starts with "- Each scenario is a mapping". If that sentence is reworded, the test fails with a StopIteration rather than a clear message. A sturdier check would compare the template's keys with QaScenario's required fields, minus the fields the engine sets (id, release, status, ambiguity). |
| `src/hscaffold/module/qa/scenario/run/run.py`, `src/hscaffold/conf/templates/qa/scenario-compiler.md` | The agent now writes `rule-refs` itself, and nothing checks it against the rule ID the same answer gives in `rules[].rule`. `_mappings` could set `rule-refs` from `rule.rule` (or check that it holds that ID), so the scenario cannot cite a rule other than the one it was written for. |
