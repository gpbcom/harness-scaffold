# 🎫 T6.11: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📏 BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)
- [📏 BR-F9-03](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md)
- [🗃️ E-F9-04](../../specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md)
- [📌 REQ-T03-07](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)
- [📝 UC-F9-05](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md)
- [📌 REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [🗃️ E-F9-01 Person](../../specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md)
- [🗃️ E-F9-02 Role](../../specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md)
- [📜 D27 Several people work on one project with the tool](../../specs/06-decisions/product/d27-several-people-work-with-the-tool.md)
- [🏗️ Git host interface](../../technical/interfaces/git-host.md#operations)
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-22 19:32 | Plan written: 19 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-22 21:33 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-22 22:54 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-22 22:54 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-22 22:54 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-22 22:54 | Wave 2: 1 of 1 tasks done | workers | ✅ |
| 2026-12-22 22:54 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-22 22:54 | Wave 3: 1 problem(s) reported by finished tasks sent to their owners: tests/module/ticket/approval/guard/helpers.py | workers | 🔁 |
| 2026-12-22 22:54 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-22 22:54 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-22 22:54 | Wave 5: 1 blocking file(s) sent to their owners: tests/module/ticket/approval/guard/helpers.py | workers | 🔁 |
| 2026-12-22 22:54 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-22 22:54 | Wave 6: 1 blocking file(s) sent to their owners: tests/module/ticket/approval/plan/test_gate.py | workers | 🔁 |
| 2026-12-22 22:54 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-22 22:54 | Wave 6: 3 of 4 tasks done | workers | ❌ |
| 2026-12-22 22:54 | Stopped in wave 6: K13 not done | workflow | ❌ |
| 2026-12-22 23:11 | Plan change approved: K13 also owns tests/module/ticket/run/run/test_resume.py, whose _approve_again awaits the now asynchronous PlanApprovalGate.check | 👤 person | 🟢 |
| 2026-12-23 00:33 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 00:33 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 00:33 | Integrate (Waves) | integrator | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-23 00:33 | Wave 7: 2 of 2 tasks done | workers | ✅ |
| 2026-12-23 00:33 | Verify 1 | verifier | ❌ 5 failures |
| 2026-12-23 00:33 | Integrate (Verify) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-23 00:33 | Verify 2 | verifier | ✅ passed |
| 2026-12-23 00:33 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 4 follow-ups |
| 2026-12-23 00:33 | Integrate (Review) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-23 00:33 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 3 follow-ups |
| 2026-12-23 00:33 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-23 01:03 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-23 01:03 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T6.11` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-22 19:17:32 |
| 🕒 Last activity | 2026-12-23 01:04:25 |
| ⏱️ **Overall ticket time** (first start to last activity) | **5h46m53s** |
| 🤖 Time with agents working (sum of runs) | 3h15m33s |
| ⏸️ Time between runs (approvals, fixes) | 2h31m19s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **25.88M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 39k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 93k | 1.91M | 4.41M | **6.41M** |
| 🔵 sonnet | 0k | 193k | 1.81M | 11.98M | **13.98M** |
| 🟣 opus | 0k | 124k | 384k | 4.98M | **5.49M** |
| **All models** | 0k | 410k | 4.10M | 21.37M | **25.88M** |

### 1. ticket-plan · 2026-12-22 19:17:32 to 19:32:53 · ⏱️ 15m20s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 19:17:32 | 19:18:45 | 1m12s | 3 |
| Check | 19:18:45 | 19:19:09 | 0m23s | 3 |
| Plan | 19:19:09 | 19:32:35 | 13m26s | 1 |
| Write | 19:32:35 | 19:32:53 | 0m17s | 2 |

Tokens of this run: 0k · 117k · 468k · 4.06M · **4.65M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T6.11 | 🟢 haiku | 19:17:32 | 19:17:39 | 0m06s | 0k | 0k | 32k | 34k | **66k** |
| ✅ claim T6.11 | 🟢 haiku | 19:17:39 | 19:17:47 | 0m08s | 0k | 0k | 32k | 34k | **66k** |
| ✅ ticket-writer T6.11 | 🔵 sonnet | 19:17:52 | 19:18:45 | 0m52s | 0k | 8k | 72k | 622k | **703k** |
| ✅ check TICKET.md T6.11 | 🟢 haiku | 19:18:45 | 19:18:53 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ ticket-writer fix T6.11 | 🔵 sonnet | 19:18:53 | 19:19:01 | 0m07s | 0k | 1k | 35k | 80k | **117k** |
| ✅ check TICKET.md T6.11 | 🟢 haiku | 19:19:01 | 19:19:09 | 0m07s | 0k | 0k | 3k | 63k | **67k** |
| ✅ planner T6.11 | 🟣 opus | 19:19:09 | 19:32:35 | 13m26s | 0k | 103k | 194k | 3.12M | **3.42M** |
| ✅ plan.py write T6.11 | 🟢 haiku | 19:32:35 | 19:32:39 | 0m03s | 0k | 0k | 32k | 34k | **66k** |
| ✅ check PLAN.md T6.11 | 🟢 haiku | 19:32:39 | 19:32:53 | 0m13s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2026-12-22 21:33:47 to 22:54:26 · ⏱️ 1h20m38s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 21:33:47 | 21:34:53 | 1m06s | 4 |
| Waves | 21:34:54 | 22:54:26 | 1h19m31s | 33 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 153k · 1.63M · 8.95M · **10.74M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.11 | 🟢 haiku | 21:33:47 | 21:34:41 | 0m54s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/3 T6.11 | 🟢 haiku | 21:34:41 | 21:34:53 | 0m12s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 2/3 T6.11 | 🟢 haiku | 21:34:41 | 21:34:53 | 0m11s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 3/3 T6.11 | 🟢 haiku | 21:34:41 | 21:34:53 | 0m11s | 0k | 1k | 33k | 34k | **69k** |
| ✅ K01 test-writer | 🔵 sonnet | 21:34:54 | 21:37:58 | 3m04s | 0k | 6k | 43k | 219k | **269k** |
| ✅ K02 test-writer | 🔵 sonnet | 21:34:54 | 21:37:56 | 3m02s | 0k | 7k | 52k | 352k | **411k** |
| ✅ K03 test-writer | 🔵 sonnet | 21:34:55 | 21:38:48 | 3m53s | 0k | 4k | 44k | 172k | **221k** |
| ✅ K04 test-writer | 🔵 sonnet | 21:34:55 | 21:37:55 | 2m59s | 0k | 16k | 66k | 917k | **1.00M** |
| ✅ K05 test-writer | 🔵 sonnet | 21:34:56 | 21:36:15 | 1m18s | 0k | 6k | 52k | 439k | **498k** |
| ✅ K06 test-writer | 🔵 sonnet | 21:34:56 | 21:38:18 | 3m21s | 0k | 8k | 66k | 583k | **657k** |
| ✅ K07 test-writer | 🔵 sonnet | 21:34:57 | 21:38:39 | 3m42s | 0k | 5k | 52k | 335k | **393k** |
| ✅ K08 test-writer | 🔵 sonnet | 21:34:57 | 21:41:07 | 6m10s | 0k | 7k | 68k | 594k | **670k** |
| ✅ integrate Waves | 🟢 haiku | 21:41:08 | 21:44:39 | 3m31s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K09 implementer | 🔵 sonnet | 21:44:41 | 21:52:29 | 7m48s | 0k | 6k | 49k | 318k | **374k** |
| ✅ integrate Waves | 🟢 haiku | 21:52:29 | 21:52:35 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K10 implementer | 🔵 sonnet | 21:52:36 | 21:59:43 | 7m07s | 0k | 5k | 47k | 317k | **370k** |
| ✅ K17 doc-writer | 🟢 haiku | 21:52:37 | 21:53:28 | 0m51s | 0k | 10k | 68k | 416k | **494k** |
| ✅ integrate Waves | 🟢 haiku | 21:59:44 | 22:00:08 | 0m23s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 22:00:08 | 22:03:26 | 3m17s | 0k | 1k | 35k | 162k | **199k** |
| ✅ integrate Waves | 🟢 haiku | 22:03:26 | 22:03:34 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K11 implementer | 🔵 sonnet | 22:03:35 | 22:10:38 | 7m02s | 0k | 5k | 49k | 379k | **434k** |
| ✅ integrate Waves | 🟢 haiku | 22:10:38 | 22:10:45 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K12 implementer | 🔵 sonnet | 22:10:46 | 22:21:14 | 10m28s | 0k | 9k | 64k | 743k | **817k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 22:21:15 | 22:21:36 | 0m20s | 0k | 1k | 34k | 158k | **193k** |
| ✅ integrate Waves | 🟢 haiku | 22:21:36 | 22:21:43 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K12 implementer | 🔵 sonnet | 22:21:43 | 22:30:13 | 8m29s | 0k | 7k | 57k | 514k | **579k** |
| ✅ integrate Waves | 🟢 haiku | 22:30:13 | 22:30:19 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K13 implementer | 🔵 sonnet | 22:30:20 | 22:45:47 | 15m27s | 0k | 4k | 49k | 383k | **437k** |
| ✅ K14 implementer | 🔵 sonnet | 22:30:20 | 22:37:00 | 6m39s | 0k | 3k | 43k | 263k | **310k** |
| ✅ K15 implementer | 🔵 sonnet | 22:30:21 | 22:35:07 | 4m45s | 0k | 3k | 43k | 218k | **265k** |
| ✅ K16 implementer | 🔵 sonnet | 22:30:22 | 22:42:13 | 11m51s | 0k | 3k | 49k | 234k | **287k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 22:45:48 | 22:45:49 | 0m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 22:46:40 | 22:47:26 | 0m46s | 0k | 5k | 61k | 360k | **426k** |
| ✅ integrate Waves | 🟢 haiku | 22:47:30 | 22:47:36 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K13 implementer | 🔵 sonnet | 22:47:37 | 22:51:41 | 4m04s | 0k | 7k | 71k | 375k | **454k** |
| ✅ integrate Waves | 🟢 haiku | 22:54:09 | 22:54:17 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ events T6.11 | 🟢 haiku | 22:54:18 | 22:54:26 | 0m08s | 0k | 2k | 34k | 35k | **72k** |

### 3. ticket-run · 2026-12-22 23:11:38 to 00:36:11 · ⏱️ 1h24m32s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 23:11:38 | 23:13:05 | 1m26s | 4 |
| Waves | 23:13:05 | 23:26:44 | 13m38s | 6 |
| Verify | 23:26:44 | 00:05:48 | 39m03s | 8 |
| Review | 00:05:48 | 00:33:31 | 27m42s | 7 |
| Finish | 00:33:31 | 00:36:11 | 2m39s | 5 |

Tokens of this run: 0k · 126k · 1.61M · 7.82M · **9.56M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.11 | 🟢 haiku | 23:11:38 | 23:12:11 | 0m33s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T6.11 | 🟢 haiku | 23:12:11 | 23:13:05 | 0m53s | 0k | 1k | 33k | 35k | **69k** |
| ✅ outline 2/3 T6.11 | 🟢 haiku | 23:12:11 | 23:12:17 | 0m05s | 0k | 1k | 33k | 35k | **69k** |
| ✅ outline 3/3 T6.11 | 🟢 haiku | 23:12:11 | 23:12:17 | 0m05s | 0k | 1k | 33k | 35k | **69k** |
| ✅ K13 implementer | 🔵 sonnet | 23:13:05 | 23:24:46 | 11m40s | 0k | 4k | 61k | 269k | **336k** |
| ✅ integrate Waves | 🟢 haiku | 23:24:46 | 23:24:52 | 0m06s | 0k | 0k | 32k | 35k | **68k** |
| ✅ K18 doc-writer | 🟢 haiku | 23:24:53 | 23:26:18 | 1m24s | 0k | 15k | 88k | 1.37M | **1.48M** |
| ✅ K19 doc-writer | 🟢 haiku | 23:24:54 | 23:25:34 | 0m40s | 0k | 6k | 62k | 459k | **528k** |
| ✅ integrate Waves | 🟢 haiku | 23:26:19 | 23:26:25 | 0m06s | 0k | 0k | 32k | 35k | **68k** |
| ✅ integrator Waves | 🔵 sonnet | 23:26:25 | 23:26:44 | 0m18s | 0k | 1k | 55k | 185k | **242k** |
| ✅ verifier round 1 | 🟢 haiku | 23:26:44 | 23:49:30 | 22m46s | 0k | 2k | 67k | 94k | **164k** |
| ✅ verdict page 0 | 🟢 haiku | 23:49:30 | 23:49:45 | 0m14s | 0k | 4k | 38k | 34k | **78k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 23:49:46 | 23:51:06 | 1m19s | 0k | 2k | 53k | 134k | **190k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 23:49:46 | 23:52:48 | 3m01s | 0k | 3k | 52k | 242k | **298k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 23:49:47 | 23:52:47 | 3m00s | 0k | 3k | 50k | 194k | **249k** |
| ✅ integrate Verify | 🟢 haiku | 23:52:48 | 23:52:55 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 23:52:56 | 00:05:41 | 12m44s | 0k | 0k | 61k | 9k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 00:05:41 | 00:05:48 | 0m06s | 0k | 1k | 35k | 35k | **72k** |
| ✅ reviewer round 1 | 🟣 opus | 00:05:48 | 00:08:33 | 2m44s | 0k | 14k | 127k | 1.50M | **1.64M** |
| ✅ FIX-K16+K08+K19 implementer (fix) | 🔵 sonnet | 00:08:34 | 00:17:18 | 8m44s | 0k | 14k | 109k | 1.02M | **1.14M** |
| ✅ K18 doc-writer (fix) | 🟢 haiku | 00:08:34 | 00:08:55 | 0m20s | 0k | 2k | 40k | 296k | **339k** |
| ✅ integrate Review | 🟢 haiku | 00:17:19 | 00:17:25 | 0m06s | 0k | 0k | 32k | 34k | **68k** |
| ✅ verifier after review 1 | 🟢 haiku | 00:17:25 | 00:32:14 | 14m48s | 0k | 0k | 65k | 43k | **109k** |
| ✅ verdict page 0 | 🟢 haiku | 00:32:14 | 00:32:26 | 0m12s | 0k | 3k | 35k | 34k | **73k** |
| ✅ reviewer round 2 | 🟣 opus | 00:32:26 | 00:33:31 | 1m04s | 0k | 5k | 62k | 358k | **426k** |
| ✅ events T6.11 | 🟢 haiku | 00:33:31 | 00:33:36 | 0m05s | 0k | 1k | 33k | 35k | **70k** |
| ✅ scribe T6.11 | 🟢 haiku | 00:33:38 | 00:34:05 | 0m26s | 0k | 5k | 41k | 170k | **217k** |
| ✅ explainer T6.11 | 🔵 sonnet | 00:33:38 | 00:36:02 | 2m24s | 0k | 20k | 134k | 980k | **1.14M** |
| ✅ docs check T6.11 1 | 🟢 haiku | 00:36:02 | 00:36:06 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T6.11 | 🟢 haiku | 00:36:07 | 00:36:11 | 0m04s | 0k | 0k | 32k | 34k | **67k** |

### 4. ticket-run · 2026-12-23 00:49:24 to 01:04:25 · ⏱️ 15m01s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 00:49:24 | 00:49:57 | 0m33s | 4 |
| Waves | | | not run | 0 |
| Verify | 00:49:58 | 01:03:47 | 13m49s | 2 |
| Review | | | not run | 0 |
| Finish | 01:03:47 | 01:04:25 | 0m38s | 5 |

Tokens of this run: 0k · 13k · 392k · 533k · **938k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.11 | 🟢 haiku | 00:49:24 | 00:49:51 | 0m27s | 0k | 3k | 37k | 36k | **77k** |
| ✅ outline 1/3 T6.11 | 🟢 haiku | 00:49:51 | 00:49:57 | 0m05s | 0k | 1k | 33k | 35k | **70k** |
| ✅ outline 2/3 T6.11 | 🟢 haiku | 00:49:51 | 00:49:57 | 0m05s | 0k | 1k | 33k | 35k | **70k** |
| ✅ outline 3/3 T6.11 | 🟢 haiku | 00:49:51 | 00:49:57 | 0m05s | 0k | 1k | 33k | 35k | **70k** |
| ✅ verifier round 1 | 🟢 haiku | 00:49:58 | 01:03:39 | 13m40s | 0k | 0k | 62k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 01:03:40 | 01:03:47 | 0m06s | 0k | 1k | 36k | 35k | **73k** |
| ✅ events T6.11 | 🟢 haiku | 01:03:47 | 01:03:54 | 0m06s | 0k | 0k | 33k | 36k | **70k** |
| ✅ docs check T6.11 1 | 🟢 haiku | 01:03:55 | 01:03:59 | 0m04s | 0k | 0k | 33k | 35k | **69k** |
| ✅ explainer T6.11 (fix links) | 🔵 sonnet | 01:04:00 | 01:04:19 | 0m19s | 0k | 2k | 46k | 205k | **254k** |
| ✅ docs check T6.11 2 | 🟢 haiku | 01:04:19 | 01:04:23 | 0m03s | 0k | 0k | 3k | 65k | **69k** |
| 🔄 integrator finish T6.11 | 🔵 sonnet | 01:04:24 | 01:04:25 | 0m01s | 0k | 0k | 36k | 0k | **36k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/module/ticket/push/approval/gate.py | The push record's subject hash is the plan's task-graph digest, so code changed after the push approval is still covered. This is not recorded as an assumption. Record it as one, or hash the tree of the push. |
| src/hscaffold/module/ticket/approval/guard.py src/hscaffold/module/ticket/approval/approver/approver.py | `refuse_agent` is written twice (ApprovalGuard and Approver), with ReleaseFlow._refuse_agent as a third copy of the same check of HSCAFFOLD_AGENT. Keep one implementation, for example have the guard call the Approver's, or share a base class. |
| src/hscaffold/module/ticket/approval/guard.py | When no active person holds a named role, the refusal action reads 'Ask one of them: .'. Say that nobody holds the role (BR-F9-02, the doctor case). Also, `event` repeats ApprovalRecord.AT_FORMAT as a literal; use the constant. |
| tests/module/ticket/approval/group/test_approval.py tests/module/ticket/approval/plan/test_gate.py tests/module/ticket/approval/push/test_gate.py | These test group/approval/approval.py, plan/approval/gate.py and push/approval/gate.py but sit under tests/module/ticket/approval/. Move them beside the tests of the sources they cover (for example a folder of the source file's name). |
| src/hscaffold/module/board/release/release.py tests/module/board/release/release/test_approval.py | `_in_host_job` (release.py:187-188) skips the approval whenever a `--local` run sees the host's CI variable, so anyone who sets `GITHUB_ACTIONS=true` on their own machine gets a local release with no approval asked and no record. That fits the option the round-1 finding offered, and the person already controls their own machine and config, so it does not hold the merge. A later ticket could also check `ci_actor()` against the CI identity, or ask the job to find a covering record (`guard.covering`) before it runs the suites. Add a test either way. |
| src/hscaffold/module/board/release/release.py src/hscaffold/module/board/README.md | On the host, the person's record stays in their own working tree, and the release only gets it if they commit it after the line 'Commit docs/releases/v<version>/approvals.json to keep the approval with the release.' The README states this honestly. Still, the release branch that the job builds never holds the approval. Carrying it to the workflow, for example as an input the job writes into the release files, would keep the two together. |
| src/hscaffold/module/board/release/release.py | `_in_host_job` uses `bool(environment.get(adapter.CI_FLAG))` without `.strip()`, while `GitHostAdapter.ci_actor` (host.py:364) strips it. So a value made only of spaces counts as CI in one place and not in the other. Strip it the same way, or share one predicate on the adapter that takes the probe's environment. |
