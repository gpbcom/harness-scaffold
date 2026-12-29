# 🎫 T9.18: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)
- [📌 REQ-T06-04: Worktrees and hand-offs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md)
- [📌 REQ-T06-21: One agent kind per role, with its tier, tools and routing](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)
- [📏 BR-F2-06: The inference agent only reads the code](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md)
- [📝 UC-F2-05: Infer the code conventions with an agent](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md)
- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [Architecture](../../technical/architecture.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
|---|---|---|---|
| 2026-12-29 12:34 | Plan written: 17 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-29 14:47 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-29 14:47 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-29 14:47 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-29 14:47 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-29 14:47 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-29 14:47 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-29 14:47 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-29 14:47 | Wave 5: 2 of 2 tasks done | workers | ✅ |
| 2026-12-29 14:47 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-29 14:47 | Wave 7: 1 of 1 tasks done | workers | ✅ |
| 2026-12-29 14:47 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-29 14:47 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-29 14:47 | Verify 2 | verifier | ✅ passed |
| 2026-12-29 14:47 | Review 1 (full) | reviewer | ✅ 0 blocking, 6 follow-ups |
| 2026-12-29 14:47 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-29 15:37 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-29 15:37 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/engine/orchestrator/README.md | In 'The throwaway areas', the UnisolatedFolder bullet and the for_read_only table row say a WARNING is logged when Git cannot run at all. That is ScratchChoice's warning. They leave out that UnisolatedFolder.prepare() always logs a WARNING that the run is not isolated, which is the warning acceptance criterion 6 asks for. Say both. Nothing written there is false, so this does not block. |
| tests/engine/orchestrator/worktree/scratch/choice/test_choice.py | Add a case for the missing-Git branch of ScratchChoice.for_read_only: set choice.git to a GitProcess whose executable does not exist, then assert that an UnisolatedFolder is returned and a WARNING is logged. K08 left this branch untested on purpose. |
| tests/engine/orchestrator/worktree/scratch/tree/test_tree.py tests/engine/orchestrator/worktree/scratch/empty/test_empty.py | Add a test that cancels prepare() partway (for example, an asyncio task cancelled after the worktree exists) and asserts that no scratch worktree, folder or lock is left. The finally/dispose path that handles this is in the code but no test covers it. The cancelled call itself belongs to T9.19. |
| src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py | git rev-parse --show-toplevel returns the linked worktree when the project is one. In that case the areas go into .<worktree name>-hscaffold beside that worktree, which is inside the waves' .<checkout>-hscaffold folder, not beside the main checkout. Consider git rev-parse --git-common-dir for the main checkout, or record the choice as a decision (assumption K14). |
| src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py | prepare() catches only OSError. A SEScratchUnavailableError raised by home.hold() skips dispose(), so an empty .<name>-hscaffold folder made by the lock attempt can stay behind. Wrap the cleanup in a finally, as ThrowawayWorktree.prepare does. |
| src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py | The engine now imports FileDigest and SEFileDigestInvalidPath from hscaffold.model.module.adoption.inference.digest. That is allowed (engine to model), but it ties the engine to a module's model. Move FileDigest beside the engine's scratch models when T9.21 removes the adoption use. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.18` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-29 12:07:53 |
| 🕒 Last activity | 2026-12-29 15:37:56 |
| ⏱️ **Overall ticket time** (first start to last activity) | **3h30m03s** |
| 🤖 Time with agents working (sum of runs) | 3h25m06s |
| ⏸️ Time between runs (approvals, fixes) | 4m57s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **15.00M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 33k · 46k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 58k | 1.17M | 2.19M | **3.42M** |
| 🔵 sonnet | 0k | 149k | 1.22M | 6.02M | **7.39M** |
| 🟣 opus | 0k | 93k | 279k | 3.83M | **4.20M** |
| **All models** | 0k | 301k | 2.67M | 12.03M | **15.00M** |

### 1. ticket-plan · 2026-12-29 12:07:53 to 12:34:24 · ⏱️ 26m31s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 12:07:53 | 12:15:29 | 7m36s | 3 |
| Check | 12:15:29 | 12:16:06 | 0m36s | 1 |
| Plan | 12:16:06 | 12:26:18 | 10m11s | 1 |
| Write | 12:26:18 | 12:34:24 | 8m05s | 2 |

Tokens of this run: 0k · 88k · 422k · 3.14M · **3.65M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.18 | 🟢 haiku | 12:07:53 | 12:10:00 | 2m07s | 0k | 0k | 31k | 33k | **65k** |
| ✅ claim T9.18 | 🟢 haiku | 12:10:01 | 12:13:16 | 3m14s | 0k | 0k | 31k | 33k | **65k** |
| ✅ ticket-writer T9.18 | 🔵 sonnet | 12:13:17 | 12:15:29 | 2m11s | 0k | 11k | 126k | 1.13M | **1.27M** |
| ✅ check TICKET.md T9.18 | 🟢 haiku | 12:15:29 | 12:16:06 | 0m36s | 0k | 0k | 31k | 34k | **66k** |
| ✅ planner T9.18 | 🟣 opus | 12:16:06 | 12:26:18 | 10m11s | 0k | 73k | 136k | 1.83M | **2.04M** |
| ✅ plan.py write T9.18 | 🟢 haiku | 12:26:18 | 12:34:11 | 7m52s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md T9.18 | 🟢 haiku | 12:34:11 | 12:34:24 | 0m12s | 0k | 1k | 33k | 34k | **69k** |

### 2. ticket-run · 2026-12-29 12:37:12 to 14:51:10 · ⏱️ 2h13m57s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:37:12 | 12:56:55 | 19m42s | 3 |
| Waves | 12:56:55 | 13:55:31 | 58m35s | 24 |
| Verify | 13:55:32 | 14:44:09 | 48m37s | 6 |
| Review | 14:44:09 | 14:47:44 | 3m34s | 1 |
| Finish | 14:47:44 | 14:51:10 | 3m25s | 5 |

Tokens of this run: 0k · 202k · 1.97M · 8.68M · **10.85M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.18 | 🟢 haiku | 12:37:12 | 12:38:08 | 0m55s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/1 T9.18 | 🟢 haiku | 12:38:08 | 12:48:08 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ outline 1/1 T9.18 | 🟢 haiku | 12:48:08 | 12:56:55 | 8m46s | 0k | 3k | 33k | 34k | **70k** |
| ✅ K01 test-writer | 🔵 sonnet | 12:56:55 | 13:01:39 | 4m43s | 0k | 6k | 45k | 126k | **178k** |
| ✅ K02 test-writer | 🔵 sonnet | 12:56:56 | 12:59:31 | 2m35s | 0k | 3k | 40k | 170k | **213k** |
| ✅ K03 test-writer | 🔵 sonnet | 12:56:56 | 12:58:46 | 1m49s | 0k | 3k | 40k | 124k | **168k** |
| ✅ K04 test-writer | 🔵 sonnet | 12:56:57 | 12:59:39 | 2m42s | 0k | 8k | 64k | 386k | **459k** |
| ✅ K05 test-writer | 🔵 sonnet | 12:56:58 | 13:02:31 | 5m33s | 0k | 8k | 61k | 258k | **328k** |
| ✅ K06 test-writer | 🔵 sonnet | 12:56:58 | 12:59:38 | 2m39s | 0k | 6k | 59k | 305k | **371k** |
| ✅ K07 test-writer | 🔵 sonnet | 12:56:59 | 13:02:18 | 5m19s | 0k | 5k | 51k | 238k | **295k** |
| ✅ K08 test-writer | 🔵 sonnet | 12:56:59 | 13:00:44 | 3m44s | 0k | 4k | 49k | 179k | **234k** |
| ✅ integrate Waves | 🟢 haiku | 13:02:31 | 13:04:17 | 1m45s | 0k | 0k | 32k | 34k | **66k** |
| ✅ K09 implementer | 🔵 sonnet | 13:04:19 | 13:11:34 | 7m15s | 0k | 6k | 54k | 288k | **349k** |
| ✅ K11 implementer | 🔵 sonnet | 13:04:20 | 13:19:40 | 15m19s | 0k | 3k | 46k | 179k | **229k** |
| ✅ integrate Waves | 🟢 haiku | 13:19:40 | 13:20:09 | 0m29s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K10 implementer | 🔵 sonnet | 13:20:11 | 13:25:42 | 5m31s | 0k | 5k | 46k | 180k | **232k** |
| ✅ integrate Waves | 🟢 haiku | 13:25:43 | 13:28:56 | 3m13s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K12 implementer | 🔵 sonnet | 13:28:58 | 13:39:20 | 10m22s | 0k | 13k | 67k | 307k | **387k** |
| ✅ K15 implementer | 🔵 sonnet | 13:28:59 | 13:38:43 | 9m44s | 0k | 4k | 49k | 131k | **184k** |
| ✅ integrate Waves | 🟢 haiku | 13:39:20 | 13:39:30 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K13 implementer | 🔵 sonnet | 13:39:32 | 13:47:27 | 7m55s | 0k | 9k | 70k | 318k | **398k** |
| ✅ K14 implementer | 🔵 sonnet | 13:39:33 | 13:46:46 | 7m13s | 0k | 7k | 68k | 385k | **461k** |
| ✅ integrate Waves | 🟢 haiku | 13:47:27 | 13:47:35 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K16 implementer | 🔵 sonnet | 13:47:37 | 13:53:48 | 6m11s | 0k | 4k | 50k | 227k | **282k** |
| ✅ integrate Waves | 🟢 haiku | 13:53:48 | 13:53:54 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K17 doc-writer | 🟢 haiku | 13:53:56 | 13:55:23 | 1m27s | 0k | 17k | 85k | 1.06M | **1.16M** |
| ✅ integrate Waves | 🟢 haiku | 13:55:24 | 13:55:31 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 13:55:32 | 14:21:43 | 26m11s | 0k | 0k | 66k | 43k | **110k** |
| ✅ verdict page 0 | 🟢 haiku | 14:21:44 | 14:21:55 | 0m11s | 0k | 3k | 34k | 34k | **73k** |
| ✅ FIX-tests/core/exception/test_catalog.py test-writer (fix) | 🔵 sonnet | 14:21:55 | 14:22:48 | 0m52s | 0k | 3k | 45k | 268k | **318k** |
| ✅ integrate Verify | 🟢 haiku | 14:22:52 | 14:23:00 | 0m07s | 0k | 0k | 32k | 34k | **68k** |
| ✅ verifier round 2 | 🟢 haiku | 14:23:00 | 14:43:58 | 20m58s | 0k | 0k | 64k | 43k | **108k** |
| ✅ verdict page 0 | 🟢 haiku | 14:43:59 | 14:44:09 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 14:44:09 | 14:47:44 | 3m34s | 0k | 19k | 143k | 1.99M | **2.16M** |
| ✅ events T9.18 | 🟢 haiku | 14:47:44 | 14:47:51 | 0m07s | 0k | 1k | 34k | 35k | **71k** |
| ✅ scribe T9.18 | 🟢 haiku | 14:47:54 | 14:48:20 | 0m26s | 0k | 6k | 54k | 131k | **192k** |
| ✅ explainer T9.18 | 🔵 sonnet | 14:47:54 | 14:50:59 | 3m05s | 0k | 33k | 143k | 810k | **987k** |
| ✅ docs check T9.18 1 | 🟢 haiku | 14:50:59 | 14:51:03 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T9.18 | 🟢 haiku | 14:51:05 | 14:51:10 | 0m04s | 0k | 0k | 32k | 34k | **67k** |

### 3. ticket-run · 2026-12-29 14:53:18 to 15:37:56 · ⏱️ 44m37s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:53:18 | 14:53:58 | 0m39s | 2 |
| Waves | | | not run | 0 |
| Verify | 14:53:58 | 15:37:05 | 43m06s | 2 |
| Review | | | not run | 0 |
| Finish | 15:37:05 | 15:37:56 | 0m50s | 3 |

Tokens of this run: 0k · 10k · 279k · 213k · **503k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.18 | 🟢 haiku | 14:53:18 | 14:53:47 | 0m28s | 0k | 3k | 36k | 35k | **76k** |
| ✅ outline 1/1 T9.18 | 🟢 haiku | 14:53:47 | 14:53:58 | 0m10s | 0k | 2k | 34k | 34k | **71k** |
| ✅ verifier round 1 | 🟢 haiku | 14:53:58 | 15:36:53 | 42m54s | 0k | 0k | 74k | 38k | **112k** |
| ✅ verdict page 0 | 🟢 haiku | 15:36:55 | 15:37:05 | 0m10s | 0k | 2k | 34k | 34k | **71k** |
| ✅ events T9.18 | 🟢 haiku | 15:37:05 | 15:37:17 | 0m11s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T9.18 1 | 🟢 haiku | 15:37:19 | 15:37:23 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| 🔄 integrator finish T9.18 | 🔵 sonnet | 15:37:24 | 15:37:56 | 0m32s | 0k | 0k | 35k | 0k | **35k** |
<!-- /timings -->
