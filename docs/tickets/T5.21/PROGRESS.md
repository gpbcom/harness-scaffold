# 🎫 T5.21: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-17](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)
- [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔀 FL-F5-02 Run a ticket](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)
- [📏 BR-F5-06 A ticket states nothing the specifications and the roadmap do not state](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
- [📏 BR-F5-07 A person reviews the code before the push](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📏 BR-F5-12 No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [📜 D46 The scope of V2 and the head-to-head](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)
- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [Configuration](../../technical/configuration.md#orchestrator)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
|---|---|---|---|
| 2026-12-23 16:28 | Plan written: 12 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-23 16:32 | Plan fixed: 12 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-23 16:49 | No task owned tests/module/ticket/review/review/lensed/choice/stand_in_lens_choice.py: given to K05 | test-writer | ➕ added |
| 2026-12-23 19:04 | Integrate (Waves): hand-off of K05 refused as a whole, out of its scope: tests/module/ticket/review/review/lensed/choice/stand_in_lens_choice.py | ticket_tree.py | ⛔ |
| 2026-12-23 19:04 | Integrate (Waves) | runner | ✅ 4 integrated, 1 blocked, not committed |
| 2026-12-23 19:04 | Wave 1: tests/module/ticket/review/review/lensed/choice/stand_in_lens_choice.py blocked K05 and no task owned it: given to K05, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-23 19:04 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 19:04 | Wave 1: 5 of 5 tasks done | workers | ✅ |
| 2026-12-23 19:04 | Wave 2: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 19:04 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-23 19:04 | Wave 3: 3 of 3 tasks done | workers | ✅ |
| 2026-12-23 19:04 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 19:04 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 19:04 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 19:04 | Verify 1 | verifier | ❌ 4 failures |
| 2026-12-23 19:04 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-23 19:04 | Verify: 2 problem(s) reported by finished tasks sent to their owners: tests/module/ticket/review/review/lensed/helpers.py, tests/module/ticket/review/review/lensed/test_full.py | workers | 🔁 |
| 2026-12-23 19:04 | Verify: 1 blocking file(s) sent to their owners: tests/module/ticket/review/panel/panel/stand_in_lens_reviewer.py | workers | 🔁 |
| 2026-12-23 19:04 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 19:04 | Verify 2 | verifier | ✅ passed |
| 2026-12-23 19:04 | Review 1 (full) | reviewer | ✅ 0 blocking, 5 follow-ups |
| 2026-12-23 19:04 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-23 19:46 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-23 19:46 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/conf/templates/ticket/review/full.md src/hscaffold/conf/templates/ticket/review/confirm.md src/hscaffold/module/ticket/review/agent/agent.py src/hscaffold/conf/README.md tests/module/ticket/review/agent/test_agent.py tests/module/ticket/review/agent/test_lens.py | ReviewAgent.values() passes no lens, and full.md line 5 and the lens hint on lines 36-37 still say lens `specifications`. A security or tests reviewer is therefore told it is the specifications reviewer, so a pack with three lenses runs three identical specifications reviews whose findings the engine then labels tests or security. The approved PLAN.md leaves this as a decision for the person until T6.16 releases conf/README.md. Once it does, add a {{lens}} placeholder to both templates, pass self.lens.value from ReviewAgent.values(), update the T5.09 test that pins the five keys, and document the placeholder and the pack's lenses key in conf/README.md. |
| src/hscaffold/module/ticket/README.md | The sentence 'The lenses of the pack are set per agent kind on their tier (BR-F5-10)' is unclear. What the code does is run every lens's reviewer as AgentKind.REVIEWER, on the reviewer's tier. Reword it to say that. |
| src/hscaffold/module/ticket/review/panel/panel.py tests/module/ticket/review/panel/panel/test_assignment.py | In assignments(), a confirm review whose finding names no known lens indexes lenses[0], which raises IndexError when lenses is empty. TicketReview never passes an empty list, because review_lenses() always gives at least one lens. Still, either guard the empty case (fall back to ReviewLens.SPECIFICATIONS) or state the precondition under Notes, with a test. |
| src/hscaffold/module/ticket/review/panel/panel.py | The semaphore is made fresh for each verdict() call and counts only that review's lenses. When several tickets run at once (TKT-16, TKT-20), their reviewers are not counted against one shared max-agents limit. Decide whether the orchestrator's global agent limit should bound the panel too, and record the decision. |
| docs/tickets/T5.21/PROGRESS.md | The row 'Plan approved by the person (group approval)' sits under the tokens-by-model table inside the timings block, not in the Events table. This looks like a harness defect in where progress.py writes the approval event during a group approval. Record it as a lesson and fix the writer. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T5.21` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-23 16:17:38 |
| 🕒 Last activity | 2026-12-23 19:46:30 |
| ⏱️ **Overall ticket time** (first start to last activity) | **3h28m51s** |
| 🤖 Time with agents working (sum of runs) | 2h59m48s |
| ⏸️ Time between runs (approvals, fixes) | 29m03s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **15.81M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 32k · 62k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 63k | 1.49M | 2.34M | **3.89M** |
| 🔵 sonnet | 0k | 160k | 1.50M | 6.67M | **8.33M** |
| 🟣 opus | 0k | 112k | 323k | 3.15M | **3.59M** |
| **All models** | 0k | 336k | 3.32M | 12.15M | **15.81M** |

### 1. ticket-plan · 2026-12-23 16:17:38 to 16:32:42 · ⏱️ 15m03s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 16:17:38 | 16:18:51 | 1m12s | 3 |
| Check | 16:18:51 | 16:18:59 | 0m07s | 1 |
| Plan | 16:18:59 | 16:28:27 | 9m28s | 1 |
| Write | 16:28:28 | 16:32:42 | 4m13s | 5 |

Tokens of this run: 0k · 115k · 557k · 3.00M · **3.67M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T5.21 | 🟢 haiku | 16:17:38 | 16:17:44 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ claim T5.21 | 🟢 haiku | 16:17:45 | 16:17:52 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ ticket-writer T5.21 | 🔵 sonnet | 16:17:53 | 16:18:51 | 0m58s | 0k | 9k | 115k | 620k | **745k** |
| ✅ check TICKET.md T5.21 | 🟢 haiku | 16:18:51 | 16:18:59 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T5.21 | 🟣 opus | 16:18:59 | 16:28:27 | 9m28s | 0k | 68k | 145k | 1.79M | **2.01M** |
| ✅ plan.py write T5.21 | 🟢 haiku | 16:28:28 | 16:28:31 | 0m03s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md T5.21 | 🟢 haiku | 16:28:32 | 16:28:42 | 0m10s | 0k | 1k | 33k | 35k | **70k** |
| ✅ planner fix T5.21 | 🟣 opus | 16:28:42 | 16:32:23 | 3m40s | 0k | 32k | 68k | 343k | **444k** |
| ✅ plan.py write fix T5.21 | 🟢 haiku | 16:32:24 | 16:32:27 | 0m03s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md fix T5.21 | 🟢 haiku | 16:32:27 | 16:32:42 | 0m14s | 0k | 1k | 33k | 35k | **69k** |

### 2. ticket-run · 2026-12-23 16:38:09 to 19:06:59 · ⏱️ 2h28m50s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 16:38:09 | 16:38:46 | 0m37s | 4 |
| Waves | 16:38:47 | 17:51:50 | 1h13m02s | 25 |
| Verify | 17:51:50 | 19:01:57 | 1h10m07s | 13 |
| Review | 19:01:58 | 19:04:05 | 2m07s | 1 |
| Finish | 19:04:05 | 19:06:59 | 2m54s | 5 |

Tokens of this run: 0k · 209k · 2.43M · 8.92M · **11.56M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.21 | 🟢 haiku | 16:38:09 | 16:38:41 | 0m32s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/3 T5.21 | 🟢 haiku | 16:38:41 | 16:38:46 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 2/3 T5.21 | 🟢 haiku | 16:38:41 | 16:38:46 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 3/3 T5.21 | 🟢 haiku | 16:38:41 | 16:38:46 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K01 test-writer | 🔵 sonnet | 16:38:47 | 16:41:28 | 2m40s | 0k | 4k | 48k | 132k | **185k** |
| ✅ K02 test-writer | 🔵 sonnet | 16:38:48 | 16:41:28 | 2m40s | 0k | 4k | 47k | 179k | **230k** |
| ✅ K03 test-writer | 🔵 sonnet | 16:38:48 | 16:41:28 | 2m39s | 0k | 4k | 47k | 178k | **229k** |
| ✅ K04 test-writer | 🔵 sonnet | 16:38:49 | 16:41:28 | 2m39s | 0k | 11k | 65k | 311k | **388k** |
| ✅ K05 test-writer | 🔵 sonnet | 16:38:49 | 16:41:28 | 2m38s | 0k | 15k | 74k | 345k | **435k** |
| ✅ K01 test-writer | 🔵 sonnet | 16:44:13 | 16:46:22 | 2m09s | 0k | 2k | 45k | 170k | **218k** |
| ✅ K03 test-writer | 🔵 sonnet | 16:44:13 | 16:46:52 | 2m39s | 0k | 5k | 58k | 299k | **363k** |
| ✅ K04 test-writer | 🔵 sonnet | 16:44:13 | 16:47:03 | 2m50s | 0k | 8k | 56k | 352k | **417k** |
| ✅ K05 test-writer | 🔵 sonnet | 16:44:13 | 16:48:38 | 4m25s | 0k | 6k | 66k | 399k | **472k** |
| ✅ integrate Waves | 🟢 haiku | 16:48:38 | 16:49:33 | 0m54s | 0k | 0k | 31k | 34k | **67k** |
| ✅ adopt Wave 1 | 🟢 haiku | 16:49:33 | 16:49:47 | 0m13s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K05 test-writer | 🔵 sonnet | 16:49:49 | 16:56:13 | 6m23s | 0k | 14k | 81k | 450k | **545k** |
| ✅ integrate Waves | 🟢 haiku | 16:56:13 | 16:56:19 | 0m05s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K06 implementer | 🔵 sonnet | 16:56:20 | 17:13:58 | 17m37s | 0k | 7k | 109k | 420k | **536k** |
| ✅ integrate Waves | 🟢 haiku | 17:13:58 | 17:14:05 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K07 implementer | 🔵 sonnet | 17:14:06 | 17:18:17 | 4m10s | 0k | 3k | 42k | 168k | **214k** |
| ✅ K08 implementer | 🔵 sonnet | 17:14:07 | 17:25:51 | 11m44s | 0k | 2k | 45k | 177k | **226k** |
| ✅ K11 doc-writer | 🟢 haiku | 17:14:07 | 17:14:30 | 0m22s | 0k | 3k | 48k | 169k | **221k** |
| ✅ integrate Waves | 🟢 haiku | 17:25:51 | 17:26:00 | 0m08s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K09 implementer | 🔵 sonnet | 17:26:01 | 17:37:47 | 11m45s | 0k | 5k | 49k | 184k | **240k** |
| ✅ integrate Waves | 🟢 haiku | 17:37:47 | 17:37:53 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K10 implementer | 🔵 sonnet | 17:37:54 | 17:50:27 | 12m32s | 0k | 5k | 59k | 253k | **317k** |
| ✅ integrate Waves | 🟢 haiku | 17:50:27 | 17:50:33 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ❌ K12 doc-writer | 🟢 haiku | 17:50:34 | 17:51:18 | 0m43s | 0k | 8k | 55k | 490k | **554k** |
| ✅ K12 doc-writer | 🟢 haiku | 17:51:18 | 17:51:43 | 0m24s | 0k | 3k | 50k | 314k | **368k** |
| ✅ integrate Waves | 🟢 haiku | 17:51:44 | 17:51:50 | 0m05s | 0k | 0k | 31k | 34k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 17:51:50 | 18:16:14 | 24m24s | 0k | 1k | 64k | 9k | **76k** |
| ✅ verdict page 0 | 🟢 haiku | 18:16:14 | 18:16:34 | 0m19s | 0k | 6k | 35k | 34k | **76k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 18:16:34 | 18:28:32 | 11m57s | 0k | 2k | 44k | 124k | **171k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 18:16:35 | 18:28:38 | 12m03s | 0k | 4k | 57k | 335k | **397k** |
| ❌ K05 test-writer (fix) | 🔵 sonnet | 18:16:36 | 18:29:01 | 12m25s | 0k | 5k | 64k | 249k | **318k** |
| ✅ integrate Verify | 🟢 haiku | 18:29:06 | 18:31:38 | 2m32s | 0k | 0k | 31k | 35k | **67k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 18:31:39 | 18:33:52 | 2m12s | 0k | 1k | 44k | 227k | **273k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 18:31:39 | 18:43:26 | 11m46s | 0k | 4k | 55k | 234k | **293k** |
| ✅ integrate Verify | 🟢 haiku | 18:43:26 | 18:43:54 | 0m27s | 0k | 0k | 31k | 35k | **67k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 18:43:55 | 18:46:13 | 2m17s | 0k | 2k | 51k | 177k | **231k** |
| ✅ integrate Verify | 🟢 haiku | 18:46:13 | 18:46:25 | 0m11s | 0k | 0k | 31k | 35k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 18:46:25 | 19:01:47 | 15m21s | 0k | 0k | 61k | 9k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 19:01:47 | 19:01:57 | 0m09s | 0k | 2k | 32k | 34k | **69k** |
| ✅ reviewer round 1 | 🟣 opus | 19:01:58 | 19:04:05 | 2m07s | 0k | 11k | 109k | 1.02M | **1.14M** |
| ✅ events T5.21 | 🟢 haiku | 19:04:05 | 19:04:14 | 0m08s | 0k | 2k | 33k | 35k | **71k** |
| ✅ scribe T5.21 | 🟢 haiku | 19:04:14 | 19:04:36 | 0m22s | 0k | 5k | 41k | 167k | **215k** |
| ✅ explainer T5.21 | 🔵 sonnet | 19:04:14 | 19:06:51 | 2m37s | 0k | 28k | 138k | 672k | **838k** |
| ✅ docs check T5.21 1 | 🟢 haiku | 19:06:51 | 19:06:54 | 0m03s | 0k | 0k | 30k | 34k | **66k** |
| ✅ timings T5.21 | 🟢 haiku | 19:06:55 | 19:06:59 | 0m03s | 0k | 0k | 31k | 34k | **66k** |

### 3. ticket-run · 2026-12-23 19:30:35 to 19:46:30 · ⏱️ 15m54s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 19:30:35 | 19:31:09 | 0m33s | 4 |
| Waves | | | not run | 0 |
| Verify | 19:31:09 | 19:46:16 | 15m06s | 2 |
| Review | | | not run | 0 |
| Finish | 19:46:16 | 19:46:30 | 0m13s | 3 |

Tokens of this run: 0k · 10k · 333k · 234k · **578k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.21 | 🟢 haiku | 19:30:35 | 19:31:04 | 0m28s | 0k | 3k | 38k | 31k | **73k** |
| ✅ outline 1/3 T5.21 | 🟢 haiku | 19:31:04 | 19:31:09 | 0m04s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 2/3 T5.21 | 🟢 haiku | 19:31:04 | 19:31:09 | 0m04s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 3/3 T5.21 | 🟢 haiku | 19:31:04 | 19:31:09 | 0m04s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 19:31:09 | 19:46:05 | 14m56s | 0k | 0k | 68k | 0k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 19:46:06 | 19:46:16 | 0m09s | 0k | 2k | 33k | 33k | **69k** |
| ✅ events T5.21 | 🟢 haiku | 19:46:16 | 19:46:22 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T5.21 1 | 🟢 haiku | 19:46:23 | 19:46:27 | 0m03s | 0k | 0k | 31k | 33k | **65k** |
| 🔄 integrator finish T5.21 | 🔵 sonnet | 19:46:28 | 19:46:30 | 0m02s | 0k | 0k | 34k | 0k | **34k** |
<!-- /timings -->
