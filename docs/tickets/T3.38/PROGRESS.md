# 🎫 T3.38: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md)
- [📏 BR-F4-14](../../specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md)
- [🗃️ E-F4-06](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
- [📜 D58](../../specs/06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)
- [📝 UC-F4-03 Check the specifications](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)
- [📏 BR-F4-13 Every persona and every entity is used](../../specs/02-functional/f04-specifications/business-rules/br-f4-13-every-persona-and-every-entity-is-used.md)
- [📏 BR-F4-08 The semantic checks ask, and never change the behaviour](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [📏 BR-F4-02 IDs never change and are never reused](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)
- [📏 BR-F3-08 Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [🗃️ E-F4-04 Glossary term](../../specs/02-functional/f04-specifications/data/e-f4-04-glossary-term.md)
- [🗃️ E-F4-02 Specification ID](../../specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md)
- [🔀 FL-F4-03 From a change to its clarifications](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md)
- [🖥️ S-F4-01: Specification check report](../../specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md)
- [🖥️ S-F4-02: Clarification questions](../../specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-23 15:32 | Plan written: 18 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-23 15:35 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-23 18:15 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-23 18:15 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-23 18:15 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-23 18:15 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-23 18:15 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-23 18:15 | Wave 3: 4 of 4 tasks done | workers | ✅ |
| 2026-12-23 18:15 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 18:15 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 18:15 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 18:15 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 18:15 | Wave 7: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 18:15 | Verify 1 | verifier | ❌ 3 failures |
| 2026-12-23 18:15 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 18:15 | Verify 2 | verifier | ✅ passed |
| 2026-12-23 18:15 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 6 follow-ups |
| 2026-12-23 18:15 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 18:15 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2026-12-23 18:15 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-23 18:47 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-23 18:47 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/module/spec/duplicate/duplicate.py src/hscaffold/module/spec/usage/usage.py | `DuplicateCheck.finding()` builds a new `DuplicateEdits(tree)` for each pair, and each one builds a new `CitationGraph`, whose index reads the citations of every page, plus a new `GlossaryPage` that reads the glossary again. `SpecIdCheck().check(tree)` also runs again in the usage, duplicate and contradiction checks, on top of the structural run. Build one graph and one IDs result per run and share them. The cost only grows with the number of pairs found, and the speed test times `candidates()` only. |
| src/hscaffold/module/spec/duplicate/duplicate.py | The duplicate check's SKIPPED_NOTICE names every page whose IDs check fails, of any kind. The usage check names only the persona and entity pages it would have judged. Limit the duplicate check's notice to persona and entity pages too, so that a broken use case or a glossary page with no ID in its file name (K07) is not named on every run. |
| src/hscaffold/module/spec/duplicate/duplicate.py src/hscaffold/module/spec/README.md | A merge only moves the citations, and the page merged away stays in place with no citer left. The next run therefore raises a usage question about that page (cite, remove or keep). Say so in the README, or tell the person in the merge option's reason. Also, when there is no glossary row, the alias option has no edit, yet picking it still counts as an answer. Consider leaving that option out when it has no edit. |
| src/hscaffold/module/spec/README.md | The section 'Refusals and approved merges' quotes the failure line as `FAIL: <n> unanswered findings. Exit code 1.`. The code writes one `FAIL  <page>  line <n>  <check>  <finding> Not answered: ...` line per finding, then `Result   FAIL: <n> unanswered findings. Exit code 1.`. Quote both lines as the code prints them. |
| src/hscaffold/module/spec/check/check.py | In the rich report, the structural line `Result   ok: ... Exit code 0.` still comes before the questions and the refusal lines, so whenever the only failures are refusals the screen shows `Exit code 0` and then `Exit code 1`. This is outside the blocking fix because S-F4-01 puts the structural result first. Consider rewording the structural line when refusing checks are present, after the owner confirms the screen. |
| src/hscaffold/module/spec/check/check.py | `specs.checks` and `specs.duplicates` are not read, so neither check can be switched off and FIELD_SHARE_MIN cannot be set. The ticket records this gap. Close it when the configuration key is wired. |
| src/hscaffold/module/spec/check/check.py src/hscaffold/module/spec/clarification/clarification.py | `SpecCheck.refusals` now runs twice on the same settled questions: once inside `settle` for the summary, then again in `check()` for the failure lines. Its DEBUG line is logged twice, but the result is correct. A later ticket could have `settle` return the refused list, or move `write_summary` back into `SpecCheck`, so the refusals are worked out once. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T3.38` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-23 15:16:51 |
| 🕒 Last activity | 2026-12-23 18:47:43 |
| ⏱️ **Overall ticket time** (first start to last activity) | **3h30m51s** |
| 🤖 Time with agents working (sum of runs) | 3h17m49s |
| ⏸️ Time between runs (approvals, fixes) | 13m02s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **22.99M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 33k · 47k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 85k | 1.49M | 2.95M | **4.53M** |
| 🔵 sonnet | 0k | 267k | 1.89M | 10.53M | **12.69M** |
| 🟣 opus | 0k | 121k | 372k | 5.27M | **5.77M** |
| **All models** | 0k | 474k | 3.76M | 18.75M | **22.99M** |

### 1. ticket-plan · 2026-12-23 15:16:51 to 15:32:14 · ⏱️ 15m23s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 15:16:51 | 15:18:15 | 1m23s | 3 |
| Check | 15:18:15 | 15:18:22 | 0m07s | 1 |
| Plan | 15:18:23 | 15:31:52 | 13m29s | 1 |
| Write | 15:31:53 | 15:32:14 | 0m21s | 2 |

Tokens of this run: 0k · 114k · 473k · 2.72M · **3.31M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T3.38 | 🟢 haiku | 15:16:51 | 15:16:57 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ claim T3.38 | 🟢 haiku | 15:16:58 | 15:17:04 | 0m06s | 0k | 0k | 31k | 33k | **65k** |
| ✅ ticket-writer T3.38 | 🔵 sonnet | 15:17:06 | 15:18:15 | 1m09s | 0k | 12k | 137k | 673k | **823k** |
| ✅ check TICKET.md T3.38 | 🟢 haiku | 15:18:15 | 15:18:22 | 0m07s | 0k | 0k | 31k | 33k | **66k** |
| ✅ planner T3.38 | 🟣 opus | 15:18:23 | 15:31:52 | 13m29s | 0k | 99k | 177k | 1.87M | **2.15M** |
| ✅ plan.py write T3.38 | 🟢 haiku | 15:31:53 | 15:31:57 | 0m03s | 0k | 0k | 31k | 33k | **65k** |
| ✅ check PLAN.md T3.38 | 🟢 haiku | 15:31:57 | 15:32:14 | 0m17s | 0k | 1k | 32k | 34k | **68k** |

### 2. ticket-run · 2026-12-23 15:36:03 to 18:18:25 · ⏱️ 2h42m21s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:36:03 | 15:37:44 | 1m40s | 4 |
| Waves | 15:37:45 | 16:57:28 | 1h19m43s | 26 |
| Verify | 16:57:28 | 17:39:40 | 42m11s | 6 |
| Review | 17:39:40 | 18:15:06 | 35m26s | 6 |
| Finish | 18:15:06 | 18:18:25 | 3m18s | 5 |

Tokens of this run: 0k · 349k · 2.95M · 15.76M · **19.06M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.38 | 🟢 haiku | 15:36:03 | 15:36:52 | 0m48s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T3.38 | 🟢 haiku | 15:36:52 | 15:37:44 | 0m51s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 2/3 T3.38 | 🟢 haiku | 15:36:52 | 15:37:11 | 0m18s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 3/3 T3.38 | 🟢 haiku | 15:36:52 | 15:37:05 | 0m13s | 0k | 1k | 32k | 33k | **67k** |
| ✅ K01 test-writer | 🔵 sonnet | 15:37:45 | 15:41:39 | 3m54s | 0k | 11k | 58k | 243k | **313k** |
| ✅ K02 test-writer | 🔵 sonnet | 15:37:45 | 15:42:48 | 5m02s | 0k | 12k | 86k | 530k | **629k** |
| ✅ K03 test-writer | 🔵 sonnet | 15:37:46 | 15:46:14 | 8m27s | 0k | 11k | 62k | 248k | **322k** |
| ✅ K04 test-writer | 🔵 sonnet | 15:37:46 | 15:45:25 | 7m38s | 0k | 13k | 91k | 519k | **625k** |
| ✅ K05 test-writer | 🔵 sonnet | 15:37:47 | 15:42:20 | 4m33s | 0k | 17k | 97k | 594k | **709k** |
| ✅ K06 test-writer | 🔵 sonnet | 15:37:48 | 15:49:28 | 11m40s | 0k | 19k | 101k | 935k | **1.06M** |
| ✅ K07 test-writer | 🔵 sonnet | 15:37:48 | 15:42:37 | 4m48s | 0k | 26k | 131k | 1.31M | **1.47M** |
| ✅ K08 test-writer | 🔵 sonnet | 15:37:49 | 15:47:09 | 9m19s | 0k | 19k | 148k | 763k | **931k** |
| ✅ integrate Waves | 🟢 haiku | 15:49:29 | 15:49:45 | 0m16s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K09 implementer | 🔵 sonnet | 15:49:46 | 16:03:46 | 14m00s | 0k | 13k | 73k | 394k | **481k** |
| ✅ K11 implementer | 🔵 sonnet | 15:49:47 | 15:57:16 | 7m29s | 0k | 9k | 67k | 367k | **444k** |
| ✅ integrate Waves | 🟢 haiku | 16:03:46 | 16:03:54 | 0m08s | 0k | 0k | 32k | 34k | **66k** |
| ✅ K10 implementer | 🔵 sonnet | 16:03:56 | 16:10:18 | 6m22s | 0k | 8k | 65k | 309k | **383k** |
| ✅ K12 implementer | 🔵 sonnet | 16:03:57 | 16:15:24 | 11m27s | 0k | 6k | 68k | 366k | **440k** |
| ✅ K13 implementer | 🔵 sonnet | 16:03:57 | 16:12:55 | 8m57s | 0k | 12k | 82k | 416k | **512k** |
| ✅ K18 doc-writer | 🟢 haiku | 16:03:58 | 16:05:28 | 1m30s | 0k | 18k | 88k | 798k | **905k** |
| ✅ integrate Waves | 🟢 haiku | 16:15:24 | 16:15:32 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K14 implementer | 🔵 sonnet | 16:15:33 | 16:29:07 | 13m34s | 0k | 14k | 95k | 511k | **621k** |
| ✅ integrate Waves | 🟢 haiku | 16:29:07 | 16:29:14 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K15 implementer | 🔵 sonnet | 16:29:15 | 16:41:28 | 12m12s | 0k | 8k | 91k | 389k | **489k** |
| ✅ integrate Waves | 🟢 haiku | 16:41:28 | 16:41:28 | 0m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ integrate Waves | 🟢 haiku | 16:44:12 | 16:44:18 | 0m06s | 0k | 0k | 30k | 34k | **66k** |
| ✅ K16 implementer | 🔵 sonnet | 16:44:19 | 16:56:05 | 11m45s | 0k | 7k | 78k | 494k | **580k** |
| ✅ integrate Waves | 🟢 haiku | 16:56:05 | 16:56:11 | 0m05s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K17 doc-writer | 🟢 haiku | 16:56:12 | 16:57:22 | 1m10s | 0k | 13k | 81k | 892k | **987k** |
| ✅ integrate Waves | 🟢 haiku | 16:57:23 | 16:57:28 | 0m05s | 0k | 0k | 31k | 34k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 16:57:28 | 17:05:35 | 8m06s | 0k | 2k | 71k | 0k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 17:05:35 | 17:05:56 | 0m20s | 0k | 6k | 36k | 34k | **78k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 17:05:57 | 17:19:12 | 13m14s | 0k | 3k | 51k | 232k | **287k** |
| ✅ integrate Verify | 🟢 haiku | 17:19:12 | 17:19:19 | 0m07s | 0k | 0k | 31k | 34k | **66k** |
| ✅ verifier round 2 | 🟢 haiku | 17:19:20 | 17:39:23 | 20m03s | 0k | 0k | 68k | 38k | **107k** |
| ✅ verdict page 0 | 🟢 haiku | 17:39:24 | 17:39:40 | 0m15s | 0k | 4k | 35k | 34k | **74k** |
| ✅ reviewer round 1 | 🟣 opus | 17:39:40 | 17:43:45 | 4m04s | 0k | 19k | 142k | 3.15M | **3.31M** |
| ✅ FIX-K16+K10+K08+K17 implementer (fix) | 🔵 sonnet | 17:43:45 | 17:56:57 | 13m11s | 0k | 6k | 74k | 477k | **558k** |
| ✅ integrate Review | 🟢 haiku | 17:56:57 | 17:57:03 | 0m06s | 0k | 0k | 30k | 34k | **66k** |
| ✅ verifier after review 1 | 🟢 haiku | 17:57:04 | 18:14:08 | 17m04s | 0k | 0k | 59k | 9k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 18:14:09 | 18:14:25 | 0m15s | 0k | 5k | 35k | 34k | **74k** |
| ✅ reviewer round 2 | 🟣 opus | 18:14:25 | 18:15:06 | 0m40s | 0k | 2k | 52k | 250k | **305k** |
| ✅ events T3.38 | 🟢 haiku | 18:15:06 | 18:15:14 | 0m07s | 0k | 2k | 33k | 35k | **70k** |
| ✅ scribe T3.38 | 🟢 haiku | 18:15:15 | 18:15:33 | 0m17s | 0k | 4k | 46k | 120k | **170k** |
| ✅ explainer T3.38 | 🔵 sonnet | 18:15:15 | 18:18:17 | 3m01s | 0k | 32k | 193k | 743k | **970k** |
| ✅ docs check T3.38 1 | 🟢 haiku | 18:18:17 | 18:18:21 | 0m03s | 0k | 0k | 30k | 34k | **65k** |
| ✅ timings T3.38 | 🟢 haiku | 18:18:21 | 18:18:25 | 0m03s | 0k | 0k | 30k | 34k | **66k** |

### 3. ticket-run · 2026-12-23 18:27:39 to 18:47:43 · ⏱️ 20m04s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 18:27:39 | 18:31:31 | 3m52s | 4 |
| Waves | | | not run | 0 |
| Verify | 18:31:31 | 18:47:29 | 15m58s | 2 |
| Review | | | not run | 0 |
| Finish | 18:47:29 | 18:47:43 | 0m13s | 3 |

Tokens of this run: 0k · 11k · 334k · 273k · **618k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.38 | 🟢 haiku | 18:27:39 | 18:31:12 | 3m33s | 0k | 3k | 36k | 37k | **77k** |
| ✅ outline 1/3 T3.38 | 🟢 haiku | 18:31:13 | 18:31:31 | 0m18s | 0k | 1k | 33k | 36k | **71k** |
| ✅ outline 2/3 T3.38 | 🟢 haiku | 18:31:13 | 18:31:19 | 0m06s | 0k | 1k | 33k | 36k | **71k** |
| ✅ outline 3/3 T3.38 | 🟢 haiku | 18:31:13 | 18:31:25 | 0m11s | 0k | 1k | 33k | 36k | **71k** |
| ✅ verifier round 1 | 🟢 haiku | 18:31:31 | 18:47:22 | 15m50s | 0k | 0k | 62k | 9k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 18:47:23 | 18:47:29 | 0m06s | 0k | 1k | 37k | 36k | **75k** |
| ✅ events T3.38 | 🟢 haiku | 18:47:29 | 18:47:35 | 0m05s | 0k | 0k | 33k | 36k | **70k** |
| ✅ docs check T3.38 1 | 🟢 haiku | 18:47:37 | 18:47:40 | 0m03s | 0k | 0k | 32k | 36k | **70k** |
| 🔄 integrator finish T3.38 | 🔵 sonnet | 18:47:41 | 18:47:43 | 0m02s | 0k | 0k | 31k | 6k | **37k** |
<!-- /timings -->
