# 🎫 T5.22: Plan questions: `covers`, the data model and the Compose file

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🗃️ E-F5-02](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [📏 BR-F5-14](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📝 UC-F5-02 Plan a ticket as a task graph](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-03 Approve a plan](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [📏 BR-F5-01 Nothing is built before a person approves the plan](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📌 REQ-T06-01 Task graph run in waves with file ownership](../../specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-17 20:48 | Plan written: 21 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-18 09:10 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-18 17:58 | Run started with --force at the person's request: the main checkout lags develop, so the stale-path check still refuses sample paths that #385 accepts | 👤 person | 🟢 |
| 2026-12-18 19:41 | Started with --force despite stale plan paths: docs/tickets/T5.22/PLAN.md: K04: its brief cites docs/specs/02-functional/f01-shop/data/e-f1-01-order.md, which does not exist and which no task of the plan creates. / docs/tickets/T5.22/PLAN.md: K04: its brief cites docs/technical/data/data-model.md, which does not exist and which no task of the plan creates. | 👤 person | ⚠️ |
| 2026-12-18 19:41 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-18 19:41 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-18 19:41 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-18 19:41 | Wave 2: 5 of 5 tasks done | workers | ✅ |
| 2026-12-18 19:41 | Wave 3: 5 of 5 tasks done | workers | ✅ |
| 2026-12-18 19:41 | Wave 4: 1 blocking file(s) sent to their owners: tests/module/ticket/plan/question/review/test_answer.py | workers | 🔁 |
| 2026-12-18 19:41 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-18 19:41 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-18 19:41 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-18 19:41 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-18 19:41 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-18 19:41 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-18 19:41 | Verify 2 | verifier | ✅ passed |
| 2026-12-18 19:41 | Review 1 (full) | reviewer | ✅ 0 blocking, 5 follow-ups |
| 2026-12-18 19:41 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-18 19:49 | The person reviewed the code and approved the push | 👤 person | 🟢 |
| 2026-12-18 19:50 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-18 19:50 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/model/module/ticket/plan/question/question.py | Move the six validate_* validators above the 'Publicly Exposed Methods' banner, so the properties recommended and key come after them. No convention test checks this, so nothing fails today. |
| src/hscaffold/module/ticket/plan/question/view/view.py, src/hscaffold/module/ticket/plan/question/review/review.py, tests/module/ticket/plan/question/view/test_view.py, tests/module/ticket/plan/question/review/test_answer.py | display() numbers the options ('1. (Recommended) ...'), but ChoicePrompt accepts only the option values ('add-task', 'keep'...), so typing '1' is refused, and an empty line does not choose the recommended option. Either accept the number and make the recommended option the default, or drop the numbers. Then add a test for each. |
| src/hscaffold/module/ticket/plan/question/task/task.py | The draft() docstring says 'requirement (str): The acceptance criterion the task covers.' Say 'The requirement ID the task covers.', as PlanTask.covers now says. |
| src/hscaffold/module/ticket/plan/question/review/review.py | review() calls questions() again before each question. Each call reruns detection, which rglobs every *.md file under docs/ and reads PLAN.md and PROGRESS.md. Compute the data model pages once per review, or skip the rescan when nothing was written. |
| src/hscaffold/module/ticket/README.md, src/hscaffold/model/module/ticket/README.md | The READMEs now name new most-connected nodes (PlanQuestionReview, PlanQuestion), but the ticket's own files do not include the redrawn .graphify/graph.svg (K18 and K20 report this). Add the redrawn svgs to the ticket's files at finish, or keep the old node list. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T5.22` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-17 20:23:47 |
| 🕒 Last activity | 2026-12-18 19:51:09 |
| ⏱️ **Overall ticket time** (first start to last activity) | **23h27m22s** |
| 🤖 Time with agents working (sum of runs) | 2h11m51s |
| ⏸️ Time between runs (approvals, fixes) | 21h15m31s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **17.67M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 34k · 45k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 80k | 1.62M | 3.63M | **5.32M** |
| 🔵 sonnet | 0k | 138k | 1.18M | 7.85M | **9.17M** |
| 🟣 opus | 0k | 73k | 416k | 2.69M | **3.18M** |
| **All models** | 0k | 292k | 3.22M | 14.16M | **17.67M** |

### 1. ticket-plan · 2026-12-17 20:23:47 to 20:48:44 · ⏱️ 24m57s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:23:47 | 20:40:13 | 16m26s | 3 |
| Check | 20:40:13 | 20:40:22 | 0m08s | 1 |
| Plan | 20:40:22 | 20:48:25 | 8m02s | 1 |
| Write | 20:48:26 | 20:48:44 | 0m18s | 2 |

Tokens of this run: 0k · 71k · 519k · 1.91M · **2.50M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T5.22 | 🟢 haiku | 20:23:47 | 20:26:56 | 3m09s | 0k | 0k | 33k | 35k | **69k** |
| ✅ claim T5.22 | 🟢 haiku | 20:26:57 | 20:29:58 | 3m00s | 0k | 0k | 33k | 35k | **69k** |
| ✅ ticket-writer T5.22 | 🔵 sonnet | 20:30:00 | 20:40:13 | 10m12s | 0k | 8k | 80k | 674k | **763k** |
| ✅ check TICKET.md T5.22 | 🟢 haiku | 20:40:13 | 20:40:22 | 0m08s | 0k | 0k | 33k | 35k | **69k** |
| ✅ planner T5.22 | 🟣 opus | 20:40:22 | 20:48:25 | 8m02s | 0k | 59k | 270k | 1.06M | **1.39M** |
| ✅ plan.py write T5.22 | 🟢 haiku | 20:48:26 | 20:48:31 | 0m04s | 0k | 0k | 33k | 35k | **69k** |
| ✅ check PLAN.md T5.22 | 🟢 haiku | 20:48:31 | 20:48:44 | 0m12s | 0k | 1k | 34k | 36k | **72k** |

### 2. ticket-run · 2026-12-18 17:29:07 to 17:29:33 · ⏱️ 0m26s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 17:29:07 | 17:29:33 | 0m26s | 1 |
| Waves | | | not run | 0 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 3k · 34k · 34k · **73k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.22 | 🟢 haiku | 17:29:07 | 17:29:33 | 0m26s | 0k | 3k | 34k | 34k | **73k** |

### 3. ticket-run · 2026-12-18 17:58:56 to 19:43:50 · ⏱️ 1h44m54s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 17:58:56 | 17:59:56 | 1m00s | 4 |
| Waves | 17:59:56 | 19:01:05 | 1h01m08s | 30 |
| Verify | 19:01:07 | 19:39:30 | 38m23s | 6 |
| Review | 19:39:30 | 19:41:42 | 2m11s | 1 |
| Finish | 19:41:42 | 19:43:50 | 2m07s | 5 |

Tokens of this run: 0k · 206k · 2.37M · 11.89M · **14.47M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.22 | 🟢 haiku | 17:58:56 | 17:59:37 | 0m40s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T5.22 | 🟢 haiku | 17:59:37 | 17:59:51 | 0m13s | 0k | 1k | 33k | 35k | **69k** |
| ✅ outline 2/3 T5.22 | 🟢 haiku | 17:59:37 | 17:59:52 | 0m14s | 0k | 1k | 33k | 35k | **70k** |
| ✅ outline 3/3 T5.22 | 🟢 haiku | 17:59:37 | 17:59:56 | 0m19s | 0k | 1k | 33k | 35k | **70k** |
| ✅ K01 test-writer | 🔵 sonnet | 17:59:56 | 18:00:39 | 0m42s | 0k | 5k | 46k | 167k | **219k** |
| ✅ K02 test-writer | 🔵 sonnet | 17:59:57 | 18:00:30 | 0m33s | 0k | 3k | 43k | 121k | **168k** |
| ✅ K03 test-writer | 🔵 sonnet | 17:59:57 | 18:00:22 | 0m24s | 0k | 2k | 40k | 119k | **163k** |
| ✅ K04 test-writer | 🔵 sonnet | 17:59:58 | 18:01:12 | 1m14s | 0k | 10k | 58k | 385k | **454k** |
| ✅ K05 test-writer | 🔵 sonnet | 17:59:58 | 18:01:11 | 1m13s | 0k | 4k | 46k | 259k | **310k** |
| ✅ K06 test-writer | 🔵 sonnet | 17:59:58 | 18:00:40 | 0m42s | 0k | 4k | 43k | 262k | **311k** |
| ✅ K07 test-writer | 🔵 sonnet | 17:59:59 | 18:02:49 | 2m50s | 0k | 15k | 69k | 627k | **712k** |
| ✅ K08 test-writer | 🔵 sonnet | 17:59:59 | 18:01:51 | 1m51s | 0k | 8k | 57k | 513k | **580k** |
| ✅ integrate Waves | 🟢 haiku | 18:02:49 | 18:03:08 | 0m19s | 0k | 0k | 33k | 35k | **68k** |
| ✅ K09 implementer | 🔵 sonnet | 18:03:10 | 18:04:35 | 1m25s | 0k | 6k | 47k | 222k | **276k** |
| ✅ K10 implementer | 🔵 sonnet | 18:03:10 | 18:05:08 | 1m58s | 0k | 4k | 44k | 358k | **407k** |
| ✅ K11 implementer | 🔵 sonnet | 18:03:11 | 18:05:16 | 2m05s | 0k | 1k | 40k | 125k | **167k** |
| ✅ K12 implementer | 🔵 sonnet | 18:03:11 | 18:04:05 | 0m53s | 0k | 1k | 36k | 161k | **199k** |
| ✅ K13 implementer | 🔵 sonnet | 18:03:11 | 18:05:15 | 2m04s | 0k | 4k | 45k | 318k | **368k** |
| ✅ integrate Waves | 🟢 haiku | 18:06:31 | 18:16:00 | 9m28s | 0k | 1k | 62k | 6k | **69k** |
| ✅ K14 implementer | 🔵 sonnet | 18:16:00 | 18:21:05 | 5m04s | 0k | 10k | 66k | 849k | **926k** |
| ✅ K15 implementer | 🔵 sonnet | 18:16:01 | 18:17:52 | 1m51s | 0k | 3k | 53k | 402k | **459k** |
| ✅ K18 doc-writer | 🟢 haiku | 18:16:01 | 18:16:39 | 0m37s | 0k | 3k | 48k | 339k | **392k** |
| ✅ K19 doc-writer | 🟢 haiku | 18:16:02 | 18:17:14 | 1m12s | 0k | 10k | 74k | 633k | **718k** |
| ✅ K20 doc-writer | 🟢 haiku | 18:16:02 | 18:16:37 | 0m35s | 0k | 3k | 45k | 318k | **368k** |
| ✅ integrate Waves | 🟢 haiku | 18:22:07 | 18:29:38 | 7m30s | 0k | 0k | 63k | 6k | **69k** |
| ❌ K16 implementer | 🔵 sonnet | 18:29:38 | 18:32:44 | 3m05s | 0k | 11k | 71k | 741k | **825k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 18:33:40 | 18:33:57 | 0m17s | 0k | 0k | 36k | 78k | **115k** |
| ✅ integrate Waves | 🟢 haiku | 18:33:57 | 18:34:06 | 0m08s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K16 implementer | 🔵 sonnet | 18:34:07 | 18:37:49 | 3m42s | 0k | 12k | 73k | 727k | **812k** |
| ✅ integrate Waves | 🟢 haiku | 18:38:49 | 18:46:07 | 7m18s | 0k | 0k | 63k | 6k | **69k** |
| ✅ K17 implementer | 🔵 sonnet | 18:46:08 | 18:47:20 | 1m11s | 0k | 1k | 46k | 165k | **213k** |
| ✅ integrate Waves | 🟢 haiku | 18:51:34 | 18:59:09 | 7m34s | 0k | 0k | 63k | 6k | **69k** |
| ✅ K21 doc-writer | 🟢 haiku | 18:59:10 | 19:00:55 | 1m45s | 0k | 17k | 104k | 1.07M | **1.19M** |
| ✅ integrate Waves | 🟢 haiku | 19:00:57 | 19:01:05 | 0m08s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 19:01:07 | 19:19:50 | 18m43s | 0k | 0k | 68k | 4k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 19:19:50 | 19:20:07 | 0m16s | 0k | 3k | 36k | 35k | **75k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 19:20:07 | 19:20:28 | 0m20s | 0k | 1k | 41k | 75k | **117k** |
| ✅ integrate Verify | 🟢 haiku | 19:20:33 | 19:20:46 | 0m13s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 2 | 🟢 haiku | 19:20:47 | 19:39:17 | 18m29s | 0k | 0k | 63k | 9k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 19:39:18 | 19:39:30 | 0m11s | 0k | 1k | 35k | 35k | **73k** |
| ✅ reviewer round 1 | 🟣 opus | 19:39:30 | 19:41:42 | 2m11s | 0k | 14k | 146k | 1.63M | **1.79M** |
| ✅ events T5.22 | 🟢 haiku | 19:41:42 | 19:41:56 | 0m13s | 0k | 2k | 36k | 36k | **74k** |
| ✅ scribe T5.22 | 🟢 haiku | 19:41:57 | 19:42:22 | 0m25s | 0k | 5k | 47k | 232k | **285k** |
| ✅ explainer T5.22 | 🔵 sonnet | 19:41:57 | 19:43:29 | 1m32s | 0k | 12k | 66k | 483k | **563k** |
| ✅ docs check T5.22 1 | 🟢 haiku | 19:43:29 | 19:43:38 | 0m09s | 0k | 0k | 33k | 35k | **69k** |
| ✅ timings T5.22 | 🟢 haiku | 19:43:40 | 19:43:50 | 0m10s | 0k | 0k | 33k | 35k | **69k** |

### 4. ticket-run · 2026-12-18 19:49:36 to 19:51:09 · ⏱️ 1m33s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 19:49:36 | 19:50:20 | 0m44s | 4 |
| Waves | | | not run | 0 |
| Verify | 19:50:20 | 19:50:44 | 0m23s | 2 |
| Review | | | not run | 0 |
| Finish | 19:50:44 | 19:51:09 | 0m25s | 3 |

Tokens of this run: 0k · 10k · 293k · 324k · **629k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.22 | 🟢 haiku | 19:49:36 | 19:50:05 | 0m29s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/3 T5.22 | 🟢 haiku | 19:50:05 | 19:50:19 | 0m14s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 2/3 T5.22 | 🟢 haiku | 19:50:05 | 19:50:18 | 0m12s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 3/3 T5.22 | 🟢 haiku | 19:50:05 | 19:50:20 | 0m14s | 0k | 1k | 32k | 34k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 19:50:20 | 19:50:29 | 0m08s | 0k | 0k | 32k | 75k | **108k** |
| ✅ verdict page 0 | 🟢 haiku | 19:50:31 | 19:50:44 | 0m12s | 0k | 1k | 32k | 34k | **68k** |
| ✅ events T5.22 | 🟢 haiku | 19:50:44 | 19:50:53 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T5.22 1 | 🟢 haiku | 19:50:55 | 19:51:05 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| 🔄 integrator finish T5.22 | 🔵 sonnet | 19:51:07 | 19:51:09 | 0m02s | 0k | 0k | 28k | 5k | **34k** |
<!-- /timings -->
