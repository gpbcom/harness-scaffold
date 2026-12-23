# 🎫 T3.04: Byte budget of what every session loads

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F7-07](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md)
- [📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)
- [🖥️ S-F7-01](../../specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md)
- [📏 BR-F7-04 Rules are rendered for each AI coding tool](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)
- [🗃️ E-F7-01 Rule](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)
- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)
- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [Performance](../../specs/05-non-functional/performance.md#statement)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-17 20:38 | Plan written: 16 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-18 09:09 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-18 11:04 | Integrate (Waves) | runner | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-18 11:04 | Wave 1: 6 of 6 tasks done | workers | ✅ |
| 2026-12-18 11:04 | Wave 2: 1 blocking file(s) sent to their owners: tests/model/core/config/rule/test_config.py | workers | 🔁 |
| 2026-12-18 11:04 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-18 11:04 | Wave 2: 1 of 1 tasks done | workers | ✅ |
| 2026-12-18 11:04 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-18 11:04 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-18 11:04 | Wave 4: 2 blocking file(s) sent to their owners: tests/module/rule/budget/test_show.py, src/hscaffold/model/core/config/rule/budget/config.py | workers | 🔁 |
| 2026-12-18 11:04 | Waves: 1 blocking file(s) sent to their owners: tests/module/rule/budget/test_show.py | workers | 🔁 |
| 2026-12-18 11:04 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-18 11:04 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-18 11:04 | Wave 5: 3 of 3 tasks done | workers | ✅ |
| 2026-12-18 11:04 | Integrate (Waves) | integrator | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-18 11:04 | Wave 6: 2 of 2 tasks done | workers | ✅ |
| 2026-12-18 11:04 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-18 11:04 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-18 11:04 | Verify 2 | verifier | ✅ passed |
| 2026-12-18 11:04 | Review 1 (full) | reviewer | ✅ 0 blocking, 5 follow-ups |
| 2026-12-18 11:04 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-18 11:10 | The person reviewed the code and approved the push | 👤 person | 🟢 |
| 2026-12-18 11:25 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-18 11:25 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/model/module/rule/README.md` | Line 34 says the measure of the files "is taken by the check that reads them, which comes with its ticket". Name `RuleBudget` and `module/rule/budget/` instead. The sentence is ambiguous rather than plainly false. Owner: K16. |
| `src/hscaffold/module/rule/budget/budget.py`, `tests/module/rule/budget/test_show.py` | `TITLE` (line 45, "Budget  bytes loaded by every session", with two spaces) is declared and documented but never used; `show()` prints the title as a literal. Make `show()` use `self.TITLE`, normalised to one space, or remove the constant and its Attributes entry. Owner: K10. |
| `src/hscaffold/model/core/config/rule/budget/config.py`, `tests/model/core/config/rule/budget/test_config.py` | Line 58 sets `__init__.__pydantic_base_init__ = True` so that keyword construction takes snake_case names while `model_validate` refuses them. This relies on an internal Pydantic flag and needs a `type: ignore`. Have the test helpers build limits with `RuleBudgetConfig.model_validate` on kebab-case keys and drop the custom `__init__`, or pin the behaviour with a test. Owner: K07. |
| `src/hscaffold/model/module/rule/budget/measure/measure.py` | `validate_limits` (around line 100) also changes underscores to hyphens in mapping keys, so the snake_case tolerance lives in two places (here and the `RuleBudgetConfig` `__init__`). Keep one once the row above is settled. Owner: K08. |
| `src/hscaffold/module/rule/budget/budget.py` | `session_files` counts the source index `rules.index-path` (`.harness/rules/index.md`) as the index, and also each tool's rendered copy (`.claude/rules/index.md` for claude-code), so the index's bytes count twice in the total. This is the conservative reading of UC-F7-07 step 1; the owner should confirm which index sessions load and record it as an assumption in `IMPLEMENTATION.md`. Owner: K10. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T3.04` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-17 20:23:46 |
| 🕒 Last activity | 2026-12-18 11:26:17 |
| ⏱️ **Overall ticket time** (first start to last activity) | **15h02m30s** |
| 🤖 Time with agents working (sum of runs) | 2h24m01s |
| ⏸️ Time between runs (approvals, fixes) | 12h38m29s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **19.21M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 43k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 94k | 1.89M | 4.35M | **6.33M** |
| 🔵 sonnet | 0k | 143k | 1.35M | 8.72M | **10.21M** |
| 🟣 opus | 0k | 60k | 395k | 2.21M | **2.66M** |
| **All models** | 0k | 298k | 3.63M | 15.27M | **19.21M** |

### 1. ticket-plan · 2026-12-17 20:23:46 to 20:38:45 · ⏱️ 14m58s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:23:46 | 20:26:52 | 3m05s | 3 |
| Check | 20:26:52 | 20:32:05 | 5m12s | 3 |
| Plan | 20:32:06 | 20:38:25 | 6m18s | 1 |
| Write | 20:38:25 | 20:38:45 | 0m20s | 2 |

Tokens of this run: 0k · 64k · 594k · 2.51M · **3.16M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T3.04 | 🟢 haiku | 20:23:46 | 20:23:53 | 0m06s | 0k | 0k | 33k | 35k | **69k** |
| ✅ claim T3.04 | 🟢 haiku | 20:23:55 | 20:24:04 | 0m09s | 0k | 0k | 33k | 35k | **69k** |
| ✅ ticket-writer T3.04 | 🔵 sonnet | 20:24:06 | 20:26:52 | 2m46s | 0k | 10k | 85k | 726k | **823k** |
| ✅ check TICKET.md T3.04 | 🟢 haiku | 20:26:52 | 20:27:56 | 1m03s | 0k | 0k | 34k | 35k | **70k** |
| ✅ ticket-writer fix T3.04 | 🔵 sonnet | 20:27:57 | 20:31:00 | 3m03s | 0k | 1k | 38k | 207k | **247k** |
| ✅ check TICKET.md T3.04 | 🟢 haiku | 20:31:01 | 20:32:05 | 1m03s | 0k | 0k | 3k | 66k | **70k** |
| ✅ planner T3.04 | 🟣 opus | 20:32:06 | 20:38:25 | 6m18s | 0k | 48k | 298k | 1.33M | **1.67M** |
| ✅ plan.py write T3.04 | 🟢 haiku | 20:38:25 | 20:38:32 | 0m07s | 0k | 0k | 33k | 35k | **68k** |
| ✅ check PLAN.md T3.04 | 🟢 haiku | 20:38:33 | 20:38:45 | 0m12s | 0k | 1k | 34k | 35k | **71k** |

### 2. ticket-run · 2026-12-18 09:12:16 to 11:05:55 · ⏱️ 1h53m39s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 09:12:16 | 09:13:22 | 1m06s | 4 |
| Waves | 09:13:22 | 10:31:01 | 1h17m38s | 34 |
| Verify | 10:31:01 | 11:02:27 | 31m25s | 6 |
| Review | 11:02:27 | 11:04:19 | 1m51s | 1 |
| Finish | 11:04:19 | 11:05:55 | 1m36s | 5 |

Tokens of this run: 0k · 221k · 2.63M · 12.46M · **15.31M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.04 | 🟢 haiku | 09:12:16 | 09:12:57 | 0m41s | 0k | 3k | 35k | 35k | **75k** |
| ✅ outline 1/3 T3.04 | 🟢 haiku | 09:12:58 | 09:13:21 | 0m23s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 2/3 T3.04 | 🟢 haiku | 09:12:58 | 09:13:22 | 0m24s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 3/3 T3.04 | 🟢 haiku | 09:12:58 | 09:13:21 | 0m23s | 0k | 1k | 32k | 34k | **68k** |
| ✅ K01 test-writer | 🔵 sonnet | 09:13:22 | 09:14:56 | 1m33s | 0k | 5k | 45k | 224k | **275k** |
| ✅ K02 test-writer | 🔵 sonnet | 09:13:23 | 09:15:47 | 2m24s | 0k | 7k | 45k | 218k | **271k** |
| ✅ K03 test-writer | 🔵 sonnet | 09:13:23 | 09:14:10 | 0m47s | 0k | 4k | 42k | 217k | **264k** |
| ✅ K04 test-writer | 🔵 sonnet | 09:13:23 | 09:16:06 | 2m42s | 0k | 18k | 72k | 841k | **932k** |
| ✅ K05 test-writer | 🔵 sonnet | 09:13:23 | 09:16:12 | 2m48s | 0k | 15k | 89k | 786k | **891k** |
| ✅ K06 test-writer | 🔵 sonnet | 09:13:24 | 09:16:18 | 2m54s | 0k | 3k | 41k | 210k | **254k** |
| ✅ integrate Waves | 🟢 haiku | 09:16:20 | 09:16:55 | 0m34s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K07 implementer | 🔵 sonnet | 09:16:56 | 09:19:32 | 2m35s | 0k | 7k | 53k | 447k | **508k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 09:20:08 | 09:20:25 | 0m17s | 0k | 0k | 33k | 117k | **151k** |
| ✅ integrate Waves | 🟢 haiku | 09:20:26 | 09:20:32 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K07 implementer | 🔵 sonnet | 09:20:34 | 09:22:13 | 1m39s | 0k | 5k | 49k | 227k | **282k** |
| ✅ integrate Waves | 🟢 haiku | 09:22:56 | 09:30:12 | 7m15s | 0k | 0k | 61k | 5k | **68k** |
| ✅ K08 implementer | 🔵 sonnet | 09:30:13 | 09:32:58 | 2m45s | 0k | 8k | 57k | 478k | **544k** |
| ✅ K15 doc-writer | 🟢 haiku | 09:30:13 | 09:31:10 | 0m57s | 0k | 9k | 75k | 583k | **668k** |
| ✅ integrate Waves | 🟢 haiku | 09:33:51 | 09:41:53 | 8m01s | 0k | 1k | 61k | 41k | **104k** |
| ✅ K09 implementer | 🔵 sonnet | 09:41:57 | 09:42:58 | 1m01s | 0k | 2k | 40k | 166k | **208k** |
| ❌ K10 implementer | 🔵 sonnet | 09:41:57 | 09:45:44 | 3m47s | 0k | 9k | 78k | 800k | **889k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 09:46:26 | 09:46:48 | 0m22s | 0k | 1k | 39k | 212k | **254k** |
| ❌ K07 implementer (fix) | 🔵 sonnet | 09:46:26 | 09:48:04 | 1m37s | 0k | 4k | 44k | 315k | **364k** |
| ✅ integrate Waves | 🟢 haiku | 09:48:04 | 09:48:11 | 0m06s | 0k | 0k | 35k | 31k | **67k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 09:48:12 | 09:48:28 | 0m16s | 0k | 1k | 36k | 158k | **196k** |
| ✅ integrate Waves | 🟢 haiku | 09:48:29 | 09:48:38 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K07 implementer (fix) | 🔵 sonnet | 09:48:38 | 09:50:39 | 2m00s | 0k | 5k | 47k | 611k | **664k** |
| ✅ integrate Waves | 🟢 haiku | 09:51:33 | 10:00:26 | 8m53s | 0k | 0k | 60k | 5k | **67k** |
| ✅ K10 implementer | 🔵 sonnet | 10:00:27 | 10:03:49 | 3m21s | 0k | 9k | 70k | 655k | **736k** |
| ✅ integrate Waves | 🟢 haiku | 10:04:29 | 10:12:31 | 8m02s | 0k | 0k | 61k | 5k | **68k** |
| ✅ K11 implementer | 🔵 sonnet | 10:12:31 | 10:13:34 | 1m02s | 0k | 3k | 54k | 228k | **285k** |
| ✅ K12 implementer | 🔵 sonnet | 10:12:32 | 10:13:39 | 1m07s | 0k | 1k | 43k | 157k | **202k** |
| ✅ K16 doc-writer | 🟢 haiku | 10:12:32 | 10:13:57 | 1m24s | 0k | 13k | 82k | 739k | **835k** |
| ✅ integrate Waves | 🟢 haiku | 10:14:27 | 10:21:03 | 6m36s | 0k | 0k | 61k | 5k | **68k** |
| ✅ K13 doc-writer | 🟢 haiku | 10:21:04 | 10:30:31 | 9m27s | 0k | 14k | 149k | 1.09M | **1.26M** |
| ✅ K14 doc-writer | 🟢 haiku | 10:21:04 | 10:22:10 | 1m05s | 0k | 10k | 70k | 708k | **789k** |
| ✅ integrate Waves | 🟢 haiku | 10:30:32 | 10:30:37 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ integrator Waves | 🔵 sonnet | 10:30:37 | 10:31:01 | 0m23s | 0k | 1k | 46k | 215k | **263k** |
| ✅ verifier round 1 | 🟢 haiku | 10:31:01 | 10:46:24 | 15m23s | 0k | 0k | 71k | 0k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 10:46:25 | 10:46:43 | 0m18s | 0k | 3k | 38k | 31k | **73k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 10:46:43 | 10:47:02 | 0m19s | 0k | 1k | 41k | 156k | **200k** |
| ✅ integrate Verify | 🟢 haiku | 10:47:03 | 10:47:10 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 10:47:11 | 11:02:13 | 15m02s | 0k | 0k | 66k | 4k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 11:02:14 | 11:02:27 | 0m12s | 0k | 3k | 34k | 34k | **72k** |
| ✅ reviewer round 1 | 🟣 opus | 11:02:27 | 11:04:19 | 1m51s | 0k | 12k | 97k | 882k | **992k** |
| ✅ events T3.04 | 🟢 haiku | 11:04:19 | 11:04:27 | 0m08s | 0k | 2k | 35k | 35k | **72k** |
| ✅ scribe T3.04 | 🟢 haiku | 11:04:27 | 11:04:50 | 0m22s | 0k | 5k | 48k | 121k | **175k** |
| ✅ explainer T3.04 | 🔵 sonnet | 11:04:27 | 11:05:45 | 1m17s | 0k | 11k | 77k | 296k | **385k** |
| ✅ docs check T3.04 1 | 🟢 haiku | 11:05:45 | 11:05:51 | 0m05s | 0k | 0k | 32k | 34k | **66k** |
| ✅ timings T3.04 | 🟢 haiku | 11:05:51 | 11:05:55 | 0m04s | 0k | 0k | 32k | 34k | **67k** |

### 3. ticket-run · 2026-12-18 11:10:55 to 11:26:17 · ⏱️ 15m22s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 11:10:55 | 11:17:49 | 6m54s | 4 |
| Waves | | | not run | 0 |
| Verify | 11:17:49 | 11:25:42 | 7m53s | 2 |
| Review | | | not run | 0 |
| Finish | 11:25:43 | 11:26:17 | 0m34s | 5 |

Tokens of this run: 0k · 12k · 411k · 311k · **735k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.04 | 🟢 haiku | 11:10:55 | 11:17:36 | 6m41s | 0k | 3k | 66k | 5k | **75k** |
| ✅ outline 1/3 T3.04 | 🟢 haiku | 11:17:36 | 11:17:41 | 0m05s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T3.04 | 🟢 haiku | 11:17:36 | 11:17:49 | 0m12s | 0k | 1k | 33k | 34k | **68k** |
| ✅ outline 3/3 T3.04 | 🟢 haiku | 11:17:36 | 11:17:41 | 0m04s | 0k | 1k | 32k | 34k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 11:17:49 | 11:25:30 | 7m40s | 0k | 0k | 70k | 0k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 11:25:31 | 11:25:42 | 0m11s | 0k | 3k | 34k | 34k | **72k** |
| ✅ events T3.04 | 🟢 haiku | 11:25:43 | 11:25:49 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T3.04 1 | 🟢 haiku | 11:25:50 | 11:25:56 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ explainer T3.04 (fix links) | 🔵 sonnet | 11:25:56 | 11:26:09 | 0m12s | 0k | 0k | 38k | 34k | **72k** |
| ✅ docs check T3.04 2 | 🟢 haiku | 11:26:09 | 11:26:15 | 0m05s | 0k | 0k | 3k | 63k | **67k** |
| 🔄 integrator finish T3.04 | 🔵 sonnet | 11:26:15 | 11:26:17 | 0m01s | 0k | 0k | 34k | 0k | **34k** |
<!-- /timings -->
