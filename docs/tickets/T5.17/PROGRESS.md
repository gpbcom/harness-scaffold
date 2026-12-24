# 🎫 T5.17: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T05-09](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)
- [📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
- [📜 D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [📝 UC-F3-08 Update the workflow packs and model catalogues](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)
- [📝 UC-F5-12 Choose the workflow pack of a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T05-10 One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)
- [📌 REQ-T06-15 The `quick` and `thorough` packs beside the default](../../specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [Configuration](../../technical/configuration.md#orchestrator)
- [Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-23 22:45 | Plan written: 14 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-23 23:06 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-24 10:24 | Integrate (Waves) | runner | ✅ 7 integrated, 0 blocked, not committed |
| 2026-12-24 10:24 | Wave 1: 7 of 7 tasks done | workers | ✅ |
| 2026-12-24 10:24 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-24 10:24 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-24 10:24 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-24 10:24 | Wave 4: 1 blocking file(s) sent to their owners: tests/engine/orchestrator/pack/run/test_run.py | workers | 🔁 |
| 2026-12-24 10:24 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-24 10:24 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-24 10:24 | Wave 5: 2 of 2 tasks done | workers | ✅ |
| 2026-12-24 10:24 | Verify 1 | verifier | ❌ 3 failures |
| 2026-12-24 10:24 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-24 10:24 | Verify: 2 blocking file(s) sent to their owners: tests/contract/ai/pack/test_rendering.py, tests/contract/ai/pack/conftest.py | workers | 🔁 |
| 2026-12-24 10:24 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-24 10:24 | Verify 2 | verifier | ✅ passed |
| 2026-12-24 10:24 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 5 follow-ups |
| 2026-12-24 10:24 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-24 10:24 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 0 follow-ups |
| 2026-12-24 10:24 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-24 10:50 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-24 10:50 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T5.17` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-23 22:35:00 |
| 🕒 Last activity | 2026-12-24 10:50:32 |
| ⏱️ **Overall ticket time** (first start to last activity) | **12h15m31s** |
| 🤖 Time with agents working (sum of runs) | 2h29m06s |
| ⏸️ Time between runs (approvals, fixes) | 9h46m24s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **21.28M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 42k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 75k | 1.61M | 3.14M | **4.83M** |
| 🔵 sonnet | 0k | 157k | 1.60M | 9.21M | **10.97M** |
| 🟣 opus | 0k | 74k | 351k | 5.06M | **5.49M** |
| **All models** | 0k | 307k | 3.55M | 17.42M | **21.28M** |

### 1. ticket-plan · 2026-12-23 22:35:00 to 22:45:39 · ⏱️ 10m39s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 22:35:00 | 22:36:24 | 1m23s | 3 |
| Check | 22:36:24 | 22:36:31 | 0m06s | 1 |
| Plan | 22:36:31 | 22:45:22 | 8m50s | 1 |
| Write | 22:45:23 | 22:45:39 | 0m16s | 2 |

Tokens of this run: 0k · 77k · 473k · 4.82M · **5.37M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T5.17 | 🟢 haiku | 22:35:00 | 22:35:06 | 0m05s | 0k | 0k | 35k | 32k | **68k** |
| ✅ claim T5.17 | 🟢 haiku | 22:35:06 | 22:35:12 | 0m05s | 0k | 0k | 32k | 35k | **68k** |
| ✅ ticket-writer T5.17 | 🔵 sonnet | 22:35:12 | 22:36:24 | 1m11s | 0k | 12k | 132k | 762k | **908k** |
| ✅ check TICKET.md T5.17 | 🟢 haiku | 22:36:24 | 22:36:31 | 0m06s | 0k | 0k | 33k | 35k | **69k** |
| ✅ planner T5.17 | 🟣 opus | 22:36:31 | 22:45:22 | 8m50s | 0k | 61k | 168k | 3.89M | **4.12M** |
| ✅ plan.py write T5.17 | 🟢 haiku | 22:45:23 | 22:45:26 | 0m02s | 0k | 0k | 35k | 32k | **68k** |
| ✅ check PLAN.md T5.17 | 🟢 haiku | 22:45:26 | 22:45:39 | 0m13s | 0k | 1k | 34k | 35k | **71k** |

### 2. ticket-run · 2026-12-24 08:25:44 to 10:27:01 · ⏱️ 2h01m16s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 08:25:44 | 08:27:22 | 1m37s | 4 |
| Waves | 08:27:22 | 09:11:52 | 44m30s | 23 |
| Verify | 09:11:53 | 10:04:04 | 52m11s | 14 |
| Review | 10:04:05 | 10:24:50 | 20m45s | 6 |
| Finish | 10:24:50 | 10:27:01 | 2m10s | 5 |

Tokens of this run: 0k · 219k · 2.73M · 12.35M · **15.30M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.17 | 🟢 haiku | 08:25:44 | 08:26:17 | 0m33s | 0k | 3k | 35k | 35k | **75k** |
| ✅ outline 1/3 T5.17 | 🟢 haiku | 08:26:17 | 08:27:22 | 1m04s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T5.17 | 🟢 haiku | 08:26:17 | 08:26:23 | 0m05s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 3/3 T5.17 | 🟢 haiku | 08:26:17 | 08:26:22 | 0m05s | 0k | 1k | 32k | 34k | **68k** |
| ✅ K01 test-writer | 🔵 sonnet | 08:27:22 | 08:31:12 | 3m50s | 0k | 3k | 42k | 125k | **171k** |
| ✅ K02 test-writer | 🔵 sonnet | 08:27:23 | 08:37:23 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ K03 test-writer | 🔵 sonnet | 08:27:23 | 08:37:15 | 9m52s | 0k | 12k | 76k | 491k | **579k** |
| ✅ K04 test-writer | 🔵 sonnet | 08:27:24 | 08:31:21 | 3m57s | 0k | 8k | 86k | 576k | **671k** |
| ✅ K05 test-writer | 🔵 sonnet | 08:27:24 | 08:33:01 | 5m37s | 0k | 7k | 74k | 396k | **478k** |
| ✅ K06 test-writer | 🔵 sonnet | 08:27:24 | 08:33:54 | 6m29s | 0k | 19k | 123k | 1.05M | **1.20M** |
| ✅ K07 test-writer | 🔵 sonnet | 08:27:25 | 08:29:43 | 2m18s | 0k | 11k | 99k | 695k | **806k** |
| ✅ K02 test-writer | 🔵 sonnet | 08:37:23 | 08:38:36 | 1m13s | 0k | 2k | 38k | 123k | **164k** |
| ✅ integrate Waves | 🟢 haiku | 08:38:36 | 08:39:08 | 0m31s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K08 implementer | 🔵 sonnet | 08:39:09 | 08:45:39 | 6m30s | 0k | 3k | 49k | 186k | **239k** |
| ✅ K09 implementer | 🔵 sonnet | 08:39:09 | 08:43:15 | 4m05s | 0k | 1k | 40k | 168k | **210k** |
| ✅ integrate Waves | 🟢 haiku | 08:45:39 | 08:46:50 | 1m10s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K10 implementer | 🔵 sonnet | 08:46:51 | 08:56:01 | 9m10s | 0k | 12k | 100k | 803k | **916k** |
| ✅ K11 implementer | 🔵 sonnet | 08:46:51 | 08:51:32 | 4m40s | 0k | 5k | 56k | 338k | **400k** |
| ✅ integrate Waves | 🟢 haiku | 08:56:01 | 08:56:10 | 0m08s | 0k | 0k | 35k | 31k | **67k** |
| ❌ K12 implementer | 🔵 sonnet | 08:56:10 | 09:00:12 | 4m02s | 0k | 6k | 53k | 283k | **343k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 09:00:13 | 09:01:00 | 0m47s | 0k | 2k | 46k | 181k | **230k** |
| ✅ integrate Waves | 🟢 haiku | 09:01:04 | 09:01:25 | 0m20s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K12 implementer | 🔵 sonnet | 09:01:27 | 09:09:51 | 8m23s | 0k | 3k | 57k | 291k | **351k** |
| ✅ integrate Waves | 🟢 haiku | 09:09:51 | 09:10:03 | 0m12s | 0k | 0k | 35k | 31k | **66k** |
| ✅ K13 doc-writer | 🟢 haiku | 09:10:04 | 09:11:43 | 1m39s | 0k | 17k | 87k | 810k | **915k** |
| ✅ K14 doc-writer | 🟢 haiku | 09:10:05 | 09:11:29 | 1m24s | 0k | 10k | 71k | 868k | **950k** |
| ✅ integrate Waves | 🟢 haiku | 09:11:44 | 09:11:52 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 09:11:53 | 09:31:29 | 19m36s | 0k | 1k | 72k | 0k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 09:31:30 | 09:31:45 | 0m15s | 0k | 4k | 35k | 34k | **74k** |
| ❌ K06 test-writer (fix) | 🔵 sonnet | 09:31:46 | 09:33:59 | 2m13s | 0k | 4k | 58k | 316k | **378k** |
| ❌ K07 test-writer (fix) | 🔵 sonnet | 09:31:47 | 09:32:25 | 0m37s | 0k | 3k | 48k | 281k | **333k** |
| ✅ K10 implementer (fix) | 🔵 sonnet | 09:31:47 | 09:35:41 | 3m53s | 0k | 2k | 45k | 137k | **184k** |
| ✅ integrate Verify | 🟢 haiku | 09:35:41 | 09:35:50 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 09:35:51 | 09:36:27 | 0m36s | 0k | 1k | 39k | 128k | **169k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 09:35:52 | 09:36:33 | 0m40s | 0k | 1k | 39k | 167k | **208k** |
| ✅ integrate Verify | 🟢 haiku | 09:36:37 | 09:36:45 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 09:36:47 | 09:41:30 | 4m42s | 0k | 5k | 65k | 588k | **659k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 09:36:48 | 09:39:44 | 2m56s | 0k | 6k | 60k | 555k | **622k** |
| ✅ integrate Verify | 🟢 haiku | 09:41:30 | 09:41:40 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 09:41:40 | 10:03:53 | 22m12s | 0k | 0k | 71k | 0k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 10:03:54 | 10:04:04 | 0m10s | 0k | 2k | 34k | 34k | **72k** |
| ✅ reviewer round 1 | 🟣 opus | 10:04:05 | 10:06:12 | 2m07s | 0k | 11k | 135k | 1.05M | **1.20M** |
| ✅ K13 doc-writer (fix) | 🟢 haiku | 10:06:12 | 10:06:30 | 0m17s | 0k | 2k | 38k | 167k | **208k** |
| ✅ integrate Review | 🟢 haiku | 10:06:30 | 10:06:36 | 0m05s | 0k | 0k | 32k | 34k | **68k** |
| ✅ verifier after review 1 | 🟢 haiku | 10:06:37 | 10:24:17 | 17m39s | 0k | 0k | 61k | 9k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 10:24:17 | 10:24:28 | 0m10s | 0k | 2k | 34k | 34k | **72k** |
| ✅ reviewer round 2 | 🟣 opus | 10:24:28 | 10:24:50 | 0m21s | 0k | 1k | 47k | 126k | **175k** |
| ✅ events T5.17 | 🟢 haiku | 10:24:50 | 10:24:59 | 0m08s | 0k | 2k | 35k | 35k | **73k** |
| ✅ scribe T5.17 | 🟢 haiku | 10:24:59 | 10:25:21 | 0m21s | 0k | 3k | 48k | 173k | **226k** |
| ✅ explainer T5.17 | 🔵 sonnet | 10:24:59 | 10:26:52 | 1m52s | 0k | 18k | 126k | 556k | **702k** |
| ✅ docs check T5.17 1 | 🟢 haiku | 10:26:52 | 10:26:56 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T5.17 | 🟢 haiku | 10:26:56 | 10:27:01 | 0m04s | 0k | 0k | 32k | 34k | **67k** |

### 3. ticket-run · 2026-12-24 10:33:21 to 10:50:32 · ⏱️ 17m10s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 10:33:21 | 10:33:55 | 0m34s | 4 |
| Waves | | | not run | 0 |
| Verify | 10:33:55 | 10:50:14 | 16m18s | 2 |
| Review | | | not run | 0 |
| Finish | 10:50:14 | 10:50:32 | 0m17s | 3 |

Tokens of this run: 0k · 11k · 349k · 254k · **614k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.17 | 🟢 haiku | 10:33:21 | 10:33:49 | 0m27s | 0k | 3k | 37k | 37k | **78k** |
| ✅ outline 1/3 T5.17 | 🟢 haiku | 10:33:49 | 10:33:54 | 0m05s | 0k | 0k | 33k | 36k | **70k** |
| ✅ outline 2/3 T5.17 | 🟢 haiku | 10:33:49 | 10:33:55 | 0m05s | 0k | 1k | 34k | 36k | **71k** |
| ✅ outline 3/3 T5.17 | 🟢 haiku | 10:33:49 | 10:33:55 | 0m05s | 0k | 1k | 34k | 36k | **71k** |
| ✅ verifier round 1 | 🟢 haiku | 10:33:55 | 10:50:03 | 16m07s | 0k | 0k | 68k | 4k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 10:50:04 | 10:50:14 | 0m09s | 0k | 2k | 38k | 32k | **73k** |
| ✅ events T5.17 | 🟢 haiku | 10:50:14 | 10:50:24 | 0m10s | 0k | 0k | 33k | 35k | **69k** |
| ✅ docs check T5.17 1 | 🟢 haiku | 10:50:25 | 10:50:29 | 0m03s | 0k | 0k | 33k | 35k | **69k** |
| 🔄 integrator finish T5.17 | 🔵 sonnet | 10:50:30 | 10:50:32 | 0m01s | 0k | 0k | 36k | 0k | **36k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/engine/orchestrator/pack/check/check.py` | Say so in the Notes of text_of(), or map the finding back to the entry's line in app.yaml. This does not affect today's shipped packs, which pass. Owning task: K10. |
| `src/hscaffold/engine/orchestrator/pack/check/check.py` | Read the words once per check, for example lazily into an attribute, and reuse the compiled pattern. Owning task: K10. |
| `src/hscaffold/engine/orchestrator/pack/check/check.py` | Prefer a scanner rule that skips the attribute name in front of `(Type):` over a docstring form that departs from the convention. Recorded for the person, since the repository already uses this form elsewhere. Owning task: K10. |
| `tests/contract/README.md` | Name every registered adapter, or write 'each registered adapter'. Owning task: K14. |
| `tests/contract/ai/pack/test_check.py tests/engine/orchestrator/pack/check/test_check.py` | Add one case that calls ensure_text on an agent-file text holding a tool's own name and checks the cause. Owning tasks: K07 and K03. |
