# 🎫 T9.65: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations)
- [📌 REQ-T02-07](../../specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)
- [📌 REQ-T02-06: A generic language pack](../../specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md)
- [📏 BR-F6-11: Every release produces its artefacts and its release note](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)
- [📝 UC-F6-11: Make a release when its step is reached](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md)
- [🗃️ E-F6-05: Release definition](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md)
- [🔀 FL-F6-03: From a reached step to a published release](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md)
- [📜 D62: Optional releases defined in the roadmap](../../specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md)
- [Language pack interface](../../technical/interfaces/language-pack.md#signatures)
- [🔌 I-T01-02: `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [Security](../../specs/05-non-functional/security.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
|---|---|---|---|
| 2026-12-29 12:38 | Plan written: 23 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-29 13:36 | No task owned tests/model/core/config/harness/config/test_config.py: given to K11 | implementer | ➕ added |
| 2026-12-29 16:46 | Integrate (Waves) | runner | ✅ 10 integrated, 0 blocked, not committed |
| 2026-12-29 16:46 | Wave 1: 10 of 10 tasks done | workers | ✅ |
| 2026-12-29 16:46 | Wave 2: tests/model/core/config/harness/config/test_config.py blocks K11, but tests/model/core/config/harness/config/test_config.py is unchanged from the ticket's base and uv run pytest "tests/model/core/config/harness/config/test_config.py" -q -n 2 passes in its home: not given, K11 retried once (TKT-19) | workflow | 🔎 |
| 2026-12-29 16:46 | Wave 2: tests/model/core/config/harness/config/test_config.py blocked K11 and no task owned it: given to K11, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-29 16:46 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-29 16:46 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-29 16:46 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-29 16:46 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-29 16:46 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-29 16:46 | Wave 5: 1 blocking file(s) sent to their owners: tests/extension/pack/python/release/test_release.py | workers | 🔁 |
| 2026-12-29 16:46 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-29 16:46 | Wave 5: 4 of 4 tasks done | workers | ✅ |
| 2026-12-29 16:46 | Wave 6: 3 of 3 tasks done | workers | ✅ |
| 2026-12-29 16:46 | Wave 7: 1 of 1 tasks done | workers | ✅ |
| 2026-12-29 16:46 | Verify 1 | verifier | ❌ 4 failures |
| 2026-12-29 16:46 | Integrate (Verify) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-29 16:46 | Verify: 1 problem(s) reported by finished tasks sent to their owners: tests/module/board/release/artefact/step/test_step.py | workers | 🔁 |
| 2026-12-29 16:46 | Verify: 2 blocking file(s) sent to their owners: tests/extension/pack/typescript/release/test_release.py, tests/module/board/release/artefact/archive/test_archive.py | workers | 🔁 |
| 2026-12-29 16:46 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-29 16:46 | Verify 2 | verifier | ✅ passed |
| 2026-12-29 16:46 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 6 follow-ups |
| 2026-12-29 16:46 | Integrate (Review) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-29 16:46 | Review fix 1: 2 README(s) the fixes changed pass readmes.py check | runner | ✅ |
| 2026-12-29 16:46 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2026-12-29 16:46 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-29 17:31 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-29 17:31 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.65` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-29 12:07:53 |
| 🕒 Last activity | 2026-12-29 17:31:53 |
| ⏱️ **Overall ticket time** (first start to last activity) | **5h24m00s** |
| 🤖 Time with agents working (sum of runs) | 5h18m20s |
| ⏸️ Time between runs (approvals, fixes) | 5m39s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **27.60M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 34k · 46k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 96k | 1.72M | 4.34M | **6.16M** |
| 🔵 sonnet | 0k | 246k | 2.23M | 11.26M | **13.74M** |
| 🟣 opus | 0k | 133k | 393k | 7.17M | **7.70M** |
| **All models** | 0k | 476k | 4.34M | 22.78M | **27.60M** |

### 1. ticket-plan · 2026-12-29 12:07:53 to 12:38:56 · ⏱️ 31m03s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 12:07:53 | 12:13:09 | 5m16s | 3 |
| Check | 12:13:10 | 12:13:21 | 0m11s | 1 |
| Plan | 12:13:22 | 12:27:18 | 13m56s | 1 |
| Write | 12:27:19 | 12:38:56 | 11m36s | 2 |

Tokens of this run: 0k · 115k · 459k · 2.31M · **2.89M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.65 | 🟢 haiku | 12:07:53 | 12:07:59 | 0m06s | 0k | 0k | 31k | 33k | **65k** |
| ✅ claim T9.65 | 🟢 haiku | 12:08:00 | 12:11:00 | 3m00s | 0k | 0k | 31k | 33k | **65k** |
| ✅ ticket-writer T9.65 | 🔵 sonnet | 12:11:06 | 12:13:09 | 2m02s | 0k | 12k | 145k | 746k | **904k** |
| ✅ check TICKET.md T9.65 | 🟢 haiku | 12:13:10 | 12:13:21 | 0m11s | 0k | 0k | 31k | 33k | **66k** |
| ✅ planner T9.65 | 🟣 opus | 12:13:22 | 12:27:18 | 13m56s | 0k | 100k | 154k | 1.39M | **1.65M** |
| ✅ plan.py write T9.65 | 🟢 haiku | 12:27:19 | 12:31:06 | 3m46s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md T9.65 | 🟢 haiku | 12:31:07 | 12:38:56 | 7m49s | 0k | 1k | 33k | 34k | **69k** |

### 2. ticket-run · 2026-12-29 12:42:21 to 16:49:46 · ⏱️ 4h07m24s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:42:21 | 12:54:22 | 12m00s | 3 |
| Waves | 12:54:23 | 14:43:51 | 1h49m28s | 36 |
| Verify | 14:43:52 | 16:09:39 | 1h25m47s | 15 |
| Review | 16:09:39 | 16:45:53 | 36m14s | 9 |
| Finish | 16:45:54 | 16:49:46 | 3m52s | 5 |

Tokens of this run: 0k · 346k · 3.56M · 20.14M · **24.05M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.65 | 🟢 haiku | 12:42:21 | 12:52:22 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ gate T9.65 | 🟢 haiku | 12:52:22 | 12:54:09 | 1m47s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/1 T9.65 | 🟢 haiku | 12:54:09 | 12:54:22 | 0m12s | 0k | 4k | 34k | 34k | **72k** |
| ✅ K01 test-writer | 🔵 sonnet | 12:54:23 | 12:59:16 | 4m53s | 0k | 13k | 63k | 316k | **393k** |
| ✅ K02 test-writer | 🔵 sonnet | 12:54:23 | 12:58:40 | 4m16s | 0k | 7k | 57k | 252k | **317k** |
| ✅ K03 test-writer | 🔵 sonnet | 12:54:24 | 12:59:04 | 4m40s | 0k | 9k | 53k | 283k | **346k** |
| ✅ K04 test-writer | 🔵 sonnet | 12:54:24 | 12:56:57 | 2m32s | 0k | 4k | 54k | 245k | **305k** |
| ✅ K05 test-writer | 🔵 sonnet | 12:54:25 | 13:01:44 | 7m19s | 0k | 4k | 58k | 247k | **310k** |
| ✅ K06 test-writer | 🔵 sonnet | 12:54:26 | 13:00:45 | 6m19s | 0k | 5k | 57k | 357k | **420k** |
| ✅ K07 test-writer | 🔵 sonnet | 12:54:26 | 13:04:28 | 10m02s | 0k | 0k | 0k | 0k | **0k** |
| ✅ K08 test-writer | 🔵 sonnet | 12:54:27 | 13:02:59 | 8m32s | 0k | 9k | 67k | 332k | **409k** |
| ✅ K09 test-writer | 🔵 sonnet | 12:57:02 | 13:03:31 | 6m28s | 0k | 9k | 52k | 464k | **526k** |
| ✅ K10 test-writer | 🔵 sonnet | 12:58:41 | 13:07:31 | 8m50s | 0k | 9k | 54k | 383k | **447k** |
| ✅ K07 test-writer | 🔵 sonnet | 13:04:28 | 13:08:21 | 3m52s | 0k | 6k | 69k | 398k | **474k** |
| ✅ integrate Waves | 🟢 haiku | 13:08:21 | 13:16:04 | 7m42s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K11 implementer | 🔵 sonnet | 13:16:05 | 13:19:41 | 3m35s | 0k | 14k | 77k | 488k | **581k** |
| ✅ K12 implementer | 🔵 sonnet | 13:16:06 | 13:26:19 | 10m13s | 0k | 8k | 56k | 356k | **421k** |
| ✅ K14 implementer | 🔵 sonnet | 13:16:07 | 13:22:48 | 6m41s | 0k | 3k | 46k | 176k | **227k** |
| ✅ blocker claims Wave 2 | 🟢 haiku | 13:26:19 | 13:28:24 | 2m05s | 0k | 0k | 32k | 34k | **68k** |
| ❌ K11 implementer | 🔵 sonnet | 13:28:25 | 13:32:11 | 3m45s | 0k | 7k | 81k | 846k | **935k** |
| ✅ adopt Wave 2 | 🟢 haiku | 13:35:57 | 13:36:06 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K11 implementer | 🔵 sonnet | 13:36:08 | 13:45:06 | 8m58s | 0k | 4k | 67k | 459k | **531k** |
| ✅ integrate Waves | 🟢 haiku | 13:45:06 | 13:45:17 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K13 implementer | 🔵 sonnet | 13:45:19 | 13:58:26 | 13m07s | 0k | 6k | 48k | 179k | **235k** |
| ✅ integrate Waves | 🟢 haiku | 13:58:26 | 13:58:33 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K15 implementer | 🔵 sonnet | 13:58:34 | 14:03:59 | 5m25s | 0k | 3k | 45k | 179k | **228k** |
| ✅ integrate Waves | 🟢 haiku | 14:03:59 | 14:04:07 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K16 implementer | 🔵 sonnet | 14:04:08 | 14:16:58 | 12m49s | 0k | 4k | 58k | 292k | **355k** |
| ✅ K17 implementer | 🔵 sonnet | 14:04:09 | 14:10:49 | 6m39s | 0k | 4k | 55k | 288k | **348k** |
| ✅ K18 implementer | 🔵 sonnet | 14:04:09 | 14:14:20 | 10m10s | 0k | 3k | 51k | 229k | **285k** |
| ✅ K19 implementer | 🔵 sonnet | 14:04:10 | 14:19:21 | 15m11s | 0k | 7k | 63k | 354k | **426k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 14:19:22 | 14:21:31 | 2m08s | 0k | 1k | 46k | 126k | **174k** |
| ✅ integrate Waves | 🟢 haiku | 14:21:31 | 14:21:38 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K16 implementer | 🔵 sonnet | 14:21:39 | 14:26:39 | 4m59s | 0k | 3k | 48k | 192k | **244k** |
| ✅ integrate Waves | 🟢 haiku | 14:26:39 | 14:26:49 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K20 implementer | 🔵 sonnet | 14:26:51 | 14:41:28 | 14m36s | 0k | 10k | 63k | 325k | **399k** |
| ✅ K21 implementer | 🔵 sonnet | 14:26:51 | 14:41:40 | 14m48s | 0k | 10k | 56k | 361k | **428k** |
| ✅ K22 doc-writer | 🟢 haiku | 14:26:52 | 14:28:08 | 1m15s | 0k | 12k | 71k | 916k | **1.00M** |
| ✅ integrate Waves | 🟢 haiku | 14:41:40 | 14:41:51 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K23 doc-writer | 🟢 haiku | 14:41:53 | 14:43:44 | 1m51s | 0k | 20k | 95k | 1.38M | **1.49M** |
| ✅ integrate Waves | 🟢 haiku | 14:43:44 | 14:43:51 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 14:43:52 | 15:05:53 | 22m01s | 0k | 2k | 67k | 43k | **113k** |
| ✅ verdict page 0 | 🟢 haiku | 15:05:54 | 15:06:13 | 0m19s | 0k | 5k | 36k | 34k | **77k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 15:06:14 | 15:16:08 | 9m53s | 0k | 1k | 43k | 173k | **219k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 15:06:15 | 15:16:07 | 9m51s | 0k | 2k | 42k | 124k | **169k** |
| ❌ K08 test-writer (fix) | 🔵 sonnet | 15:06:16 | 15:16:46 | 10m30s | 0k | 3k | 51k | 133k | **187k** |
| ✅ K09 test-writer (fix) | 🔵 sonnet | 15:06:16 | 15:16:09 | 9m52s | 0k | 1k | 44k | 132k | **178k** |
| ✅ integrate Verify | 🟢 haiku | 15:16:46 | 15:16:56 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 15:16:58 | 15:17:47 | 0m49s | 0k | 2k | 43k | 168k | **214k** |
| ✅ K09 test-writer (fix) | 🔵 sonnet | 15:16:59 | 15:17:27 | 0m28s | 0k | 2k | 45k | 172k | **219k** |
| ✅ K08 test-writer (fix) | 🔵 sonnet | 15:16:59 | 15:27:47 | 10m47s | 0k | 2k | 44k | 225k | **272k** |
| ✅ integrate Verify | 🟢 haiku | 15:27:47 | 15:27:57 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K08 test-writer (fix) | 🔵 sonnet | 15:27:59 | 15:29:30 | 1m31s | 0k | 3k | 51k | 410k | **466k** |
| ✅ integrate Verify | 🟢 haiku | 15:29:30 | 15:29:38 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 15:29:39 | 16:09:28 | 39m49s | 0k | 0k | 64k | 9k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 16:09:29 | 16:09:39 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 16:09:39 | 16:16:35 | 6m56s | 0k | 25k | 177k | 5.32M | **5.53M** |
| ✅ K23 doc-writer (fix) | 🟢 haiku | 16:16:36 | 16:17:13 | 0m36s | 0k | 5k | 54k | 410k | **470k** |
| ✅ K22 doc-writer (fix) | 🟢 haiku | 16:16:37 | 16:16:57 | 0m19s | 0k | 2k | 42k | 172k | **217k** |
| ✅ integrate Review | 🟢 haiku | 16:17:13 | 16:17:22 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ READMEs of review fix 1 | 🟢 haiku | 16:17:23 | 16:17:33 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ readmes.py check after review fix 1 | 🟢 haiku | 16:17:33 | 16:17:36 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 16:17:37 | 16:44:15 | 26m37s | 0k | 0k | 72k | 0k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 16:44:17 | 16:44:26 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ reviewer round 2 | 🟣 opus | 16:44:26 | 16:45:53 | 1m27s | 0k | 7k | 61k | 449k | **518k** |
| ✅ events T9.65 | 🟢 haiku | 16:45:54 | 16:46:05 | 0m11s | 0k | 3k | 36k | 36k | **75k** |
| ✅ scribe T9.65 | 🟢 haiku | 16:46:06 | 16:46:28 | 0m22s | 0k | 4k | 46k | 163k | **214k** |
| ✅ explainer T9.65 | 🔵 sonnet | 16:46:06 | 16:49:36 | 3m29s | 0k | 37k | 182k | 757k | **978k** |
| ✅ docs check T9.65 1 | 🟢 haiku | 16:49:36 | 16:49:40 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T9.65 | 🟢 haiku | 16:49:42 | 16:49:46 | 0m04s | 0k | 0k | 32k | 34k | **67k** |

### 3. ticket-run · 2026-12-29 16:52:01 to 17:31:53 · ⏱️ 39m52s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 16:52:01 | 16:52:43 | 0m41s | 2 |
| Waves | | | not run | 0 |
| Verify | 16:52:43 | 17:31:14 | 38m31s | 2 |
| Review | | | not run | 0 |
| Finish | 17:31:14 | 17:31:53 | 0m38s | 5 |

Tokens of this run: 0k · 13k · 322k · 321k · **658k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.65 | 🟢 haiku | 16:52:01 | 16:52:29 | 0m27s | 0k | 3k | 36k | 35k | **76k** |
| ✅ outline 1/1 T9.65 | 🟢 haiku | 16:52:29 | 16:52:43 | 0m13s | 0k | 4k | 35k | 34k | **74k** |
| ✅ verifier round 1 | 🟢 haiku | 16:52:43 | 17:31:03 | 38m20s | 0k | 0k | 69k | 4k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 17:31:04 | 17:31:14 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ events T9.65 | 🟢 haiku | 17:31:14 | 17:31:27 | 0m13s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T9.65 1 | 🟢 haiku | 17:31:29 | 17:31:34 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ explainer T9.65 (fix links) | 🔵 sonnet | 17:31:35 | 17:31:46 | 0m11s | 0k | 1k | 44k | 77k | **122k** |
| ✅ docs check T9.65 2 | 🟢 haiku | 17:31:46 | 17:31:50 | 0m03s | 0k | 0k | 3k | 63k | **67k** |
| 🔄 integrator finish T9.65 | 🔵 sonnet | 17:31:51 | 17:31:53 | 0m01s | 0k | 0k | 35k | 0k | **35k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
|---|---|
| src/hscaffold/extension/pack/README.md | pack.py gains the optional operations `release_version` and `release_artefacts`, and `configured` now also refuses a `release` key. The README's list of optional operations (around line 140) and its `TAKES_COMMANDS` bullet do not mention either. Add both operations with their empty defaults, and add the `release` refusal. |
| src/hscaffold/module/board/README.md | The Mermaid flowchart draws `image --> checksums`, and the business-rule row says 'One version is written into each package, image and binary'. An image has no file in sha256sums.txt: it is tagged, not checksummed. A binary carries the version in its output names, not written into it. Remove the image arrow, or label it as the digest that T9.66 records, and reword the row. |
| src/hscaffold/model/core/config/language/config.py src/hscaffold/model/core/config/language/release/config.py src/hscaffold/model/core/config/release/config.py src/hscaffold/model/core/config/release/artefact/config.py src/hscaffold/model/module/board/release/artefact/file/file.py | In the shared checkout these five files are not ruff-formatted, and two lines have trailing whitespace (W291 at language/release/config.py:95 and release/artefact/config.py:133). The diff also re-wraps raise calls in LanguageConfig that were already formatted, which is out of scope. `finish` formats them in its clean tree, so CI will pass, but run `uv run ruff format` on them now so that the uncommitted code the person reviews is the code that will be committed. |
| src/hscaffold/module/board/release/artefact/output/output.py tests/module/board/release/artefact/output/test_output.py | If two outputs of a binary share a file name in different folders, they are copied to the same versioned name and the second overwrites the first without warning. Refuse that case with SEArtefactFileMissingError or a dedicated error, and add a test. |
| src/hscaffold/module/board/release/artefact/archive/archive.py | make() reads every member into memory and builds the .tar.gz in a BytesIO, so a large archive's memory use grows with its size. This is acceptable for now, since the release is no hot path. If large archives appear, consider streaming each member to disk. |
| tests/contract/ | The requirement asks the contract suite to check the two optional operations, their defaults and their models on every registered pack. The ticket tests them per pack in tests/extension/pack/. Add the contract check, here or in a later ticket. |
| src/hscaffold/model/core/config/language/config.py | The fix diff also rewraps three messages in validate_toolchain and validate_commands (lines 84-85, 106-109, 112-115), though no finding asked for it: the two `raise SELanguageConfigInvalidCommands(...)` calls are split over four lines with no trailing comma after `action`, and the toolchain action is split into two implicitly joined strings. ruff format normally joins such a call back onto one line (115 characters, under the 120 limit), but the recorded ruff-format evidence reports the file as formatted. Restore origin/develop's one-line form of these three messages. If the CI `ruff format --check` flags the file, this becomes the fix. |
