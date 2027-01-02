# 🎫 T2.01: Language pack interface, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations)
- [📌 REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md#tests)
- [📌 REQ-T02-01 A language is added by a pack, never by changing the engine](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📌 REQ-T01-06 The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)
- [📜 D3 Language packs](../../specs/06-decisions/product/d3-language-packs.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#tests)
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-08 09:19 | Plan written: 17 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-08 09:52 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-08 10:13 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-08 10:13 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-08 10:13 | Wave 2: 1 blocking file(s) sent to their owners: tests/contracts/language_packs/fakes/incomplete_language_pack.py | workers | 🔁 |
| 2026-12-08 10:13 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-08 10:13 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-08 10:13 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-08 10:13 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-08 10:13 | Wave 3: 5 of 5 tasks done | workers | ✅ |
| 2026-12-08 10:13 | Wave 4: 1 blocking file(s) sent to their owners: src/hscaffold/models/language_packs/descriptions/description.py | workers | 🔁 |
| 2026-12-08 10:13 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-08 10:13 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-08 10:13 | Verify 1 (1 not applicable) | verifier | ❌ 5 failures |
| 2026-12-08 10:13 | Integrate (Verify) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-08 10:13 | Verify 2 (1 not applicable) | verifier | ❌ 1 failures |
| 2026-12-08 10:13 | Stopped: checks failing. Open: pytest tests: return exception_class("claude-code", self.CAUSE, self.ACTION) # type: ignore[call-arg] > return exception_class(self.CAUSE, self.ACTION) ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ E TypeError: | workflow | ❌ |
| 2026-12-08 10:13 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T2.01 continues it | workflow | ⚠️ |
| 2026-12-08 10:31 | Plan changed with the person's approval: K01 now owns tests/exceptions/test_exception_catalog.py, which builds an error that takes a pack_id | person | ✅ |
| 2026-12-08 10:36 | Verify 1 (1 not applicable) | verifier | ❌ 2 failures |
| 2026-12-08 10:36 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-08 10:36 | Verify 2 (1 not applicable) | verifier | ❌ 1 failures |
| 2026-12-08 10:36 | Verify 3 (1 not applicable) | verifier | ❌ 1 failures |
| 2026-12-08 10:36 | Stopped: checks failing. Open: pytest tests: 4 failed, 4075 passed, 10 skipped. All four failures are in tests/exceptions/test_exception_catalog.py:45 (TestExceptionCatalog::test_every_exception_class_keeps_the_contract, parametrized exit-code-class, message, exit-code and str): TypeError: SELanguagePackError.__init__() missing 1 | workflow | ❌ |
| 2026-12-08 10:36 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T2.01 continues it | workflow | ⚠️ |
| 2026-12-08 10:40 | Verify 1 | verifier | ✅ passed |
| 2026-12-08 10:40 | Review 1 (full) | reviewer | ✅ 0 blocking, 6 follow-ups |
| 2026-12-08 10:40 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-08 10:43 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-08 10:43 | Verify 1 (1 not applicable) | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T2.01` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-08 09:06:05 |
| 🕒 Last activity | 2026-12-08 10:44:18 |
| ⏱️ **Overall ticket time** (first start to last activity) | **1h38m12s** |
| 🤖 Time with agents working (sum of runs) | 39m08s |
| ⏸️ Time between runs (approvals, fixes) | 59m04s |
| 🔁 Workflow runs | 5 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **15.66M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 32k · 88k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 132k | 1.61M | 2.87M | **4.61M** |
| 🔵 sonnet | 0k | 179k | 1.30M | 6.74M | **8.22M** |
| 🟣 opus | 0k | 90k | 220k | 2.53M | **2.84M** |
| **All models** | 0k | 402k | 3.13M | 12.13M | **15.66M** |

### 1. ticket-plan · 2026-12-08 09:06:05 to 09:20:04 · ⏱️ 13m58s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 09:06:05 | 09:07:00 | 0m55s | 2 |
| Check | 09:07:00 | 09:07:05 | 0m04s | 1 |
| Plan | 09:07:05 | 09:17:01 | 9m55s | 1 |
| Write | 09:17:01 | 09:20:04 | 3m02s | 2 |

Tokens of this run: 0k · 145k · 440k · 2.60M · **3.19M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T2.01 | 🟢 haiku | 09:06:05 | 09:06:10 | 0m05s | 0k | 0k | 29k | 32k | **62k** |
| ✅ ticket-writer T2.01 | 🔵 sonnet | 09:06:11 | 09:07:00 | 0m49s | 0k | 8k | 75k | 448k | **531k** |
| ✅ check TICKET.md T2.01 | 🟢 haiku | 09:07:00 | 09:07:05 | 0m04s | 0k | 0k | 30k | 32k | **63k** |
| ✅ planner T2.01 | 🟣 opus | 09:07:05 | 09:17:01 | 9m55s | 0k | 77k | 127k | 1.72M | **1.93M** |
| ✅ scribe T2.01 | 🟢 haiku | 09:17:01 | 09:19:52 | 2m50s | 0k | 58k | 145k | 336k | **540k** |
| ✅ check PLAN.md T2.01 | 🟢 haiku | 09:19:53 | 09:20:04 | 0m10s | 0k | 1k | 31k | 32k | **65k** |

### 2. ticket-run · 2026-12-08 09:57:40 to 10:13:10 · ⏱️ 15m29s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 09:57:40 | 09:58:03 | 0m22s | 4 |
| Waves | 09:58:03 | 10:10:27 | 12m23s | 28 |
| Verify | 10:10:27 | 10:13:00 | 2m33s | 6 |
| Review | | | not run | 0 |
| Finish | 10:13:00 | 10:13:10 | 0m09s | 1 |

Tokens of this run: 0k · 195k · 1.61M · 6.83M · **8.63M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T2.01 | 🟢 haiku | 09:57:40 | 09:57:54 | 0m14s | 0k | 1k | 36k | 31k | **69k** |
| ✅ outline 1/3 T2.01 | 🟢 haiku | 09:57:55 | 09:58:01 | 0m05s | 0k | 1k | 31k | 33k | **65k** |
| ✅ outline 2/3 T2.01 | 🟢 haiku | 09:57:55 | 09:58:03 | 0m07s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 3/3 T2.01 | 🟢 haiku | 09:57:55 | 09:58:03 | 0m07s | 0k | 1k | 31k | 33k | **66k** |
| ✅ K01 test-writer | 🔵 sonnet | 09:58:03 | 09:58:40 | 0m37s | 0k | 4k | 45k | 158k | **208k** |
| ✅ K02 test-writer | 🔵 sonnet | 09:58:03 | 09:59:15 | 1m11s | 0k | 10k | 54k | 312k | **377k** |
| ✅ K03 test-writer | 🔵 sonnet | 09:58:03 | 09:59:02 | 0m58s | 0k | 9k | 50k | 255k | **315k** |
| ✅ K04 test-writer | 🔵 sonnet | 09:58:03 | 09:59:08 | 1m04s | 0k | 10k | 53k | 304k | **369k** |
| ✅ K05 test-writer | 🔵 sonnet | 09:58:03 | 09:59:15 | 1m11s | 0k | 9k | 51k | 391k | **452k** |
| ✅ K06 test-writer | 🔵 sonnet | 09:58:03 | 09:58:44 | 0m40s | 0k | 4k | 48k | 213k | **266k** |
| ✅ K07 test-writer | 🔵 sonnet | 09:58:04 | 10:00:03 | 1m59s | 0k | 20k | 72k | 444k | **538k** |
| ✅ K08 test-writer | 🔵 sonnet | 09:58:04 | 09:58:49 | 0m45s | 0k | 5k | 45k | 244k | **296k** |
| ✅ integrate Waves | 🟢 haiku | 10:00:03 | 10:00:09 | 0m06s | 0k | 0k | 31k | 33k | **65k** |
| ❌ K09 implementer | 🔵 sonnet | 10:00:10 | 10:01:03 | 0m53s | 0k | 3k | 41k | 247k | **293k** |
| ✅ K15 implementer | 🔵 sonnet | 10:00:10 | 10:00:28 | 0m18s | 0k | 0k | 35k | 113k | **149k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 10:01:12 | 10:02:07 | 0m55s | 0k | 2k | 38k | 284k | **325k** |
| ✅ integrate Waves | 🟢 haiku | 10:02:08 | 10:02:12 | 0m04s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K09 implementer | 🔵 sonnet | 10:02:13 | 10:02:58 | 0m45s | 0k | 3k | 38k | 163k | **205k** |
| ✅ integrate Waves | 🟢 haiku | 10:03:06 | 10:03:37 | 0m30s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K10 implementer | 🔵 sonnet | 10:03:37 | 10:05:04 | 1m27s | 0k | 12k | 50k | 327k | **390k** |
| ✅ K11 implementer | 🔵 sonnet | 10:03:37 | 10:05:35 | 1m58s | 0k | 18k | 57k | 452k | **528k** |
| ✅ K12 implementer | 🔵 sonnet | 10:03:37 | 10:05:22 | 1m44s | 0k | 15k | 53k | 376k | **444k** |
| ✅ K13 implementer | 🔵 sonnet | 10:03:37 | 10:05:33 | 1m56s | 0k | 15k | 56k | 481k | **553k** |
| ✅ K17 doc-writer | 🟢 haiku | 10:03:37 | 10:04:00 | 0m22s | 0k | 3k | 46k | 250k | **299k** |
| ✅ integrate Waves | 🟢 haiku | 10:05:44 | 10:06:17 | 0m32s | 0k | 0k | 31k | 33k | **65k** |
| ❌ K14 implementer | 🔵 sonnet | 10:06:17 | 10:07:00 | 0m42s | 0k | 4k | 49k | 184k | **238k** |
| ✅ K10 implementer (fix) | 🔵 sonnet | 10:07:08 | 10:07:20 | 0m12s | 0k | 0k | 32k | 77k | **110k** |
| ✅ integrate Waves | 🟢 haiku | 10:07:31 | 10:08:03 | 0m31s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K14 implementer | 🔵 sonnet | 10:08:03 | 10:08:44 | 0m40s | 0k | 4k | 49k | 238k | **292k** |
| ✅ integrate Waves | 🟢 haiku | 10:08:52 | 10:09:18 | 0m25s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K16 doc-writer | 🟢 haiku | 10:09:18 | 10:10:22 | 1m04s | 0k | 16k | 65k | 346k | **428k** |
| ✅ integrate Waves | 🟢 haiku | 10:10:22 | 10:10:27 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier round 1 | 🟢 haiku | 10:10:27 | 10:11:28 | 1m00s | 0k | 1k | 39k | 68k | **109k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 10:11:28 | 10:11:43 | 0m14s | 0k | 0k | 35k | 76k | **112k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 10:11:28 | 10:11:48 | 0m19s | 0k | 1k | 39k | 121k | **163k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 10:11:28 | 10:11:53 | 0m25s | 0k | 1k | 36k | 153k | **191k** |
| ✅ integrate Verify | 🟢 haiku | 10:11:54 | 10:12:00 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier round 2 | 🟢 haiku | 10:12:00 | 10:13:00 | 1m00s | 0k | 1k | 1k | 105k | **107k** |
| ✅ events T2.01 | 🟢 haiku | 10:13:00 | 10:13:10 | 0m09s | 0k | 2k | 34k | 34k | **71k** |

### 3. ticket-run · 2026-12-08 10:31:58 to 10:36:15 · ⏱️ 4m16s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 10:31:58 | 10:32:22 | 0m23s | 4 |
| Waves | | | not run | 0 |
| Verify | 10:32:22 | 10:36:08 | 3m46s | 8 |
| Review | | | not run | 0 |
| Finish | 10:36:08 | 10:36:15 | 0m06s | 1 |

Tokens of this run: 0k · 15k · 358k · 770k · **1.14M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T2.01 | 🟢 haiku | 10:31:58 | 10:32:13 | 0m14s | 0k | 2k | 36k | 31k | **69k** |
| ✅ outline 1/3 T2.01 | 🟢 haiku | 10:32:13 | 10:32:20 | 0m06s | 0k | 1k | 31k | 33k | **65k** |
| ✅ outline 2/3 T2.01 | 🟢 haiku | 10:32:13 | 10:32:20 | 0m06s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 3/3 T2.01 | 🟢 haiku | 10:32:13 | 10:32:22 | 0m08s | 0k | 1k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 10:32:22 | 10:33:21 | 0m59s | 0k | 1k | 36k | 32k | **70k** |
| ✅ DOC-PLAN.md scribe (fix) | 🟢 haiku | 10:33:21 | 10:33:26 | 0m05s | 0k | 0k | 36k | 32k | **69k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 10:33:21 | 10:33:42 | 0m20s | 0k | 1k | 42k | 157k | **201k** |
| ✅ integrate Verify | 🟢 haiku | 10:33:42 | 10:33:48 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ verifier round 2 | 🟢 haiku | 10:33:48 | 10:34:46 | 0m57s | 0k | 1k | 4k | 64k | **70k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 10:34:46 | 10:35:04 | 0m18s | 0k | 0k | 35k | 160k | **197k** |
| ✅ integrate Verify | 🟢 haiku | 10:35:04 | 10:35:10 | 0m05s | 0k | 0k | 3k | 60k | **64k** |
| ✅ verifier round 3 | 🟢 haiku | 10:35:10 | 10:36:08 | 0m57s | 0k | 0k | 4k | 64k | **69k** |
| ✅ events T2.01 | 🟢 haiku | 10:36:08 | 10:36:15 | 0m06s | 0k | 1k | 32k | 33k | **67k** |

### 4. ticket-run · 2026-12-08 10:38:00 to 10:41:50 · ⏱️ 3m49s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 10:38:00 | 10:38:26 | 0m25s | 4 |
| Waves | | | not run | 0 |
| Verify | 10:38:26 | 10:38:32 | 0m06s | 1 |
| Review | 10:38:33 | 10:40:30 | 1m56s | 1 |
| Finish | 10:40:30 | 10:41:50 | 1m19s | 5 |

Tokens of this run: 0k · 37k · 456k · 1.59M · **2.08M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T2.01 | 🟢 haiku | 10:38:00 | 10:38:17 | 0m17s | 0k | 2k | 32k | 33k | **68k** |
| ✅ outline 1/3 T2.01 | 🟢 haiku | 10:38:17 | 10:38:25 | 0m08s | 0k | 1k | 30k | 32k | **65k** |
| ✅ outline 2/3 T2.01 | 🟢 haiku | 10:38:17 | 10:38:24 | 0m06s | 0k | 1k | 31k | 32k | **65k** |
| ✅ outline 3/3 T2.01 | 🟢 haiku | 10:38:17 | 10:38:26 | 0m08s | 0k | 1k | 31k | 32k | **65k** |
| ✅ verifier round 1 | 🟢 haiku | 10:38:26 | 10:38:32 | 0m06s | 0k | 0k | 30k | 71k | **102k** |
| ✅ reviewer round 1 | 🟣 opus | 10:38:33 | 10:40:30 | 1m56s | 0k | 12k | 93k | 805k | **911k** |
| ✅ events T2.01 | 🟢 haiku | 10:40:30 | 10:40:35 | 0m04s | 0k | 0k | 30k | 32k | **64k** |
| ✅ scribe T2.01 | 🟢 haiku | 10:40:35 | 10:41:02 | 0m27s | 0k | 6k | 49k | 167k | **223k** |
| ✅ explainer T2.01 | 🔵 sonnet | 10:40:35 | 10:41:41 | 1m06s | 0k | 9k | 65k | 317k | **392k** |
| ✅ docs check T2.01 1 | 🟢 haiku | 10:41:41 | 10:41:45 | 0m04s | 0k | 0k | 30k | 32k | **63k** |
| ✅ timings T2.01 | 🟢 haiku | 10:41:46 | 10:41:50 | 0m03s | 0k | 0k | 30k | 32k | **63k** |

### 5. ticket-run · 2026-12-08 10:42:44 to 10:44:18 · ⏱️ 1m34s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 10:42:44 | 10:43:08 | 0m24s | 4 |
| Waves | | | not run | 0 |
| Verify | 10:43:09 | 10:43:15 | 0m06s | 1 |
| Review | | | not run | 0 |
| Finish | 10:43:15 | 10:44:18 | 1m02s | 3 |

Tokens of this run: 0k · 8k · 262k · 343k · **614k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T2.01 | 🟢 haiku | 10:42:44 | 10:42:59 | 0m14s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 1/3 T2.01 | 🟢 haiku | 10:42:59 | 10:43:04 | 0m05s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 2/3 T2.01 | 🟢 haiku | 10:42:59 | 10:43:08 | 0m09s | 0k | 2k | 32k | 68k | **103k** |
| ✅ outline 3/3 T2.01 | 🟢 haiku | 10:42:59 | 10:43:06 | 0m07s | 0k | 1k | 32k | 33k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 10:43:09 | 10:43:15 | 0m06s | 0k | 0k | 31k | 73k | **105k** |
| ✅ events T2.01 | 🟢 haiku | 10:43:15 | 10:43:20 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T2.01 1 | 🟢 haiku | 10:43:21 | 10:43:25 | 0m03s | 0k | 0k | 31k | 33k | **65k** |
| ✅ integrator finish T2.01 | 🔵 sonnet | 10:43:25 | 10:44:18 | 0m52s | 0k | 0k | 37k | 33k | **71k** |
<!-- /timings -->
