# 🎫 T3.34: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md)
- [📏 BR-F4-10](../../specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md)
- [🗃️ E-F4-04](../../specs/02-functional/f04-specifications/data/e-f4-04-glossary-term.md)
- [🗃️ E-F4-06](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
- [📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Performance](../../specs/05-non-functional/performance.md#statement)
<!-- /ticket:specs -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/module/spec/glossary/page/page.py src/hscaffold/module/spec/README.md | The default glossary page `00-vision/glossary.md` has no ID in its file name, so `SpecIdCheck` refuses it with "No ID in the file name" (the K06 workaround shows this). When there is no glossary, the recommended option of AC5, "Create the glossary page 00-vision/glossary.md", points to a page that makes `spec check` fail. Settle this before the checks are wired into `spec check`: either the ID check exempts the configured glossary page, or the default changes. Record it as an open question if the specifications do not settle it. |
| src/hscaffold/module/spec/README.md | The README says the `specs.glossary` and `specs.checks` keys are keys "of `app.yaml`", in the status note and under "Not wired yet". UC-F4-08 makes them keys of `harness.yaml`. Fix both sentences. |
| src/hscaffold/module/spec/glossary/drift/drift.py | `DriftCheck` is also the name of `hscaffold.engine.managed.drift.drift.DriftCheck`. The project's own glossary defines Drift as a generated file edited by hand. Consider renaming the class to `TerminologyDriftCheck` so the engine itself keeps one term, one word. |
| src/hscaffold/module/spec/glossary/page/page.py | One invalid row (an empty definition, or an alias equal to its own term) raises `SEGlossaryUnreadable`, which skips both checks for the whole glossary. Consider asking about that row and reading the others. |
| src/hscaffold/module/spec/glossary/check/check.py | Nothing fills `GlossaryTerm.pages`: the field is always `[]`. Either compute it from the pages the check reads, or state in the README that it is left for later. |
| src/hscaffold/module/spec/glossary/check/check.py src/hscaffold/module/spec/glossary/variant/variant.py | The five-letter stem also matches derived words that are not other words for the term: `enforced`/`enforcement` for Enforcer, `engineering` for Engine, `decisive` for Decision. Every bold emphasis of up to four words outside the Exceptions list is also asked about. On a real corpus this will be noisy. Consider requiring that a second word differ from the term only in a word of a multi-word term, or limiting stems to multi-word terms. |
| src/hscaffold/module/spec/glossary/check/check.py src/hscaffold/module/spec/glossary/drift/drift.py | Each check walks the specifications folder again (`tree.paths()` then `tree.add`), although `SpecCheck.read` has already added every page. The `known` set is also rebuilt for every page in `_page_findings`. Build it once per run, and walk the folder only when the tree is empty. |
| src/hscaffold/command/spec/spec.py | The checks are not passed to `SpecCheck` by the command, and `specs.glossary`/`specs.checks` are not read. The README says so and the roadmap row does not list `command/`. Name the ticket that wires the semantic checks (T3.33 and T3.34) into the command and the configuration. |
| tests/module/spec/glossary/test_speed.py | The limit is 15 s, read as the budget plus the 50 percent the Measure allows, and the generated pages are tiny. Consider pages of realistic length (a few hundred words) and a glossary closer to the project's size (about 60 terms), so that the run time means something. |
| src/hscaffold/module/spec/glossary/variant/variant.py tests/module/spec/glossary/variant/test_variant.py | The new `-ies` rule of `GlossaryVariant._singular` applies to every word of more than four letters, so a singular that ends in `-ies` loses its form: `series` becomes `sery` and `species` becomes `specy`. For a term or alias written that way, `exact` and `pattern` then become `sery(?:e?s)?`, which never matches `series` on a page. Nothing is reported falsely, but the alias hint and the question about a second word for that term are lost. `quizzes` becomes `quizz`, and `analyses`, the plural of the term `analysis`, still gets a question. Keep a short list of words that keep their `-ies` ending (`series`, `species`), like `ES_STEMS`, and add those cases to the `normalised` parametrisation of test_variant.py. |
| src/hscaffold/module/spec/glossary/variant/variant.py | `GlossaryVariant` no longer logs at all, but it still takes a `logger` argument, stores it and lists it under `Attributes:`. Drop the argument and the attribute, or record in the class Notes that the variant stays silent and its callers log the counts. |
| tests/module/spec/glossary/test_speed.py | `test_the_debug_records_grow_with_the_pages_not_the_words` relies on `hscaffold` records propagating to caplog's root handler. Also assert that at least one DEBUG record from `hscaffold.module.spec.glossary` was captured. Without that, a later logging setup that turns off propagation would make the bound pass with no records at all. |

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-19 18:27 | Plan written: 12 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-19 18:39 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-19 22:31 | Integrate (Waves) | runner | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-19 22:31 | Wave 1: 6 of 6 tasks done | workers | ✅ |
| 2026-12-19 22:31 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-19 22:31 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-19 22:31 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 22:31 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 22:31 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 22:31 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 22:31 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 22:31 | Verify 1 | verifier | ✅ passed |
| 2026-12-19 22:31 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 9 follow-ups |
| 2026-12-19 22:31 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 22:31 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 3 follow-ups |
| 2026-12-19 22:31 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-21 09:00 | The person reviewed the code and approved the push | 👤 person | 🟢 |
| 2026-12-21 09:41 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-21 09:41 | develop moved: src/hscaffold/module/spec/README.md merged with it, both sides kept (L-126) | integrator | ✅ |
| 2026-12-21 09:41 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T3.34` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-19 17:58:11 |
| 🕒 Last activity | 2026-12-21 09:41:34 |
| ⏱️ **Overall ticket time** (first start to last activity) | **39h43m23s** |
| 🤖 Time with agents working (sum of runs) | 5h02m33s |
| ⏸️ Time between runs (approvals, fixes) | 34h40m49s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **17.60M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 43k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 86k | 1.54M | 3.15M | **4.77M** |
| 🔵 sonnet | 0k | 117k | 961k | 6.38M | **7.45M** |
| 🟣 opus | 0k | 129k | 331k | 4.91M | **5.37M** |
| **All models** | 0k | 332k | 2.83M | 14.43M | **17.60M** |

### 1. ticket-plan · 2026-12-19 17:58:11 to 18:28:07 · ⏱️ 29m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 17:58:11 | 18:02:03 | 3m51s | 3 |
| Check | 18:02:08 | 18:12:20 | 10m11s | 3 |
| Plan | 18:12:21 | 18:27:43 | 15m22s | 1 |
| Write | 18:27:43 | 18:28:07 | 0m24s | 2 |

Tokens of this run: 0k · 108k · 460k · 2.94M · **3.51M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T3.34 | 🟢 haiku | 17:58:11 | 17:59:19 | 1m07s | 0k | 0k | 32k | 34k | **66k** |
| ✅ claim T3.34 | 🟢 haiku | 17:59:21 | 18:00:27 | 1m06s | 0k | 0k | 32k | 34k | **66k** |
| ✅ ticket-writer T3.34 | 🔵 sonnet | 18:00:29 | 18:02:03 | 1m34s | 0k | 8k | 83k | 555k | **647k** |
| ✅ check TICKET.md T3.34 | 🟢 haiku | 18:02:08 | 18:03:23 | 1m14s | 0k | 0k | 32k | 34k | **68k** |
| ✅ ticket-writer fix T3.34 | 🔵 sonnet | 18:03:24 | 18:03:43 | 0m19s | 0k | 2k | 38k | 234k | **276k** |
| ✅ check TICKET.md T3.34 | 🟢 haiku | 18:03:44 | 18:12:20 | 8m35s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T3.34 | 🟣 opus | 18:12:21 | 18:27:43 | 15m22s | 0k | 93k | 143k | 1.94M | **2.18M** |
| ✅ plan.py write T3.34 | 🟢 haiku | 18:27:43 | 18:27:48 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T3.34 | 🟢 haiku | 18:27:50 | 18:28:07 | 0m17s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2026-12-19 18:40:52 to 22:32:49 · ⏱️ 3h51m56s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 18:40:52 | 18:47:21 | 6m28s | 4 |
| Waves | 18:47:22 | 20:35:31 | 1h48m08s | 18 |
| Verify | 20:35:31 | 21:12:49 | 37m17s | 2 |
| Review | 21:12:49 | 22:30:59 | 1h18m09s | 6 |
| Finish | 22:30:59 | 22:32:49 | 1m49s | 5 |

Tokens of this run: 0k · 197k · 1.92M · 11.01M · **13.13M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.34 | 🟢 haiku | 18:40:52 | 18:42:03 | 1m10s | 0k | 3k | 36k | 36k | **75k** |
| ✅ outline 1/3 T3.34 | 🟢 haiku | 18:42:03 | 18:46:32 | 4m28s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T3.34 | 🟢 haiku | 18:42:03 | 18:44:28 | 2m24s | 0k | 0k | 33k | 34k | **68k** |
| ✅ outline 3/3 T3.34 | 🟢 haiku | 18:42:03 | 18:47:21 | 5m17s | 0k | 1k | 33k | 34k | **69k** |
| ✅ K01 test-writer | 🔵 sonnet | 18:47:22 | 18:48:45 | 1m22s | 0k | 3k | 41k | 214k | **260k** |
| ✅ K02 test-writer | 🔵 sonnet | 18:47:23 | 18:49:26 | 2m03s | 0k | 3k | 47k | 330k | **381k** |
| ✅ K03 test-writer | 🔵 sonnet | 18:47:24 | 18:49:30 | 2m06s | 0k | 5k | 48k | 235k | **290k** |
| ✅ K04 test-writer | 🔵 sonnet | 18:47:24 | 18:49:11 | 1m47s | 0k | 7k | 49k | 235k | **291k** |
| ✅ K05 test-writer | 🔵 sonnet | 18:47:25 | 18:50:29 | 3m04s | 0k | 5k | 46k | 231k | **283k** |
| ✅ K06 test-writer | 🔵 sonnet | 18:47:26 | 18:49:38 | 2m12s | 0k | 14k | 80k | 1.02M | **1.11M** |
| ✅ integrate Waves | 🟢 haiku | 18:50:30 | 18:51:03 | 0m33s | 0k | 0k | 33k | 35k | **68k** |
| ✅ K07 implementer | 🔵 sonnet | 18:51:05 | 18:53:20 | 2m15s | 0k | 5k | 48k | 319k | **372k** |
| ✅ K08 implementer | 🔵 sonnet | 18:51:05 | 18:54:16 | 3m11s | 0k | 1k | 43k | 177k | **223k** |
| ✅ integrate Waves | 🟢 haiku | 18:54:34 | 19:18:00 | 23m25s | 0k | 0k | 62k | 6k | **69k** |
| ✅ K09 implementer | 🔵 sonnet | 19:18:00 | 19:24:47 | 6m46s | 0k | 12k | 70k | 669k | **752k** |
| ✅ integrate Waves | 🟢 haiku | 19:24:47 | 19:41:49 | 17m01s | 0k | 0k | 62k | 6k | **69k** |
| ✅ K10 implementer | 🔵 sonnet | 19:41:50 | 19:48:35 | 6m44s | 0k | 12k | 69k | 731k | **813k** |
| ✅ integrate Waves | 🟢 haiku | 19:48:35 | 20:10:31 | 21m56s | 0k | 0k | 63k | 6k | **69k** |
| ✅ K11 implementer | 🔵 sonnet | 20:10:33 | 20:13:14 | 2m41s | 0k | 12k | 64k | 497k | **574k** |
| ✅ integrate Waves | 🟢 haiku | 20:14:35 | 20:31:53 | 17m17s | 0k | 0k | 62k | 6k | **69k** |
| ✅ K12 doc-writer | 🟢 haiku | 20:31:54 | 20:35:08 | 3m14s | 0k | 28k | 122k | 1.87M | **2.02M** |
| ✅ integrate Waves | 🟢 haiku | 20:35:10 | 20:35:31 | 0m20s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 20:35:31 | 21:12:34 | 37m02s | 0k | 0k | 67k | 9k | **77k** |
| ✅ verdict page 0 | 🟢 haiku | 21:12:36 | 21:12:49 | 0m12s | 0k | 2k | 35k | 35k | **73k** |
| ✅ reviewer round 1 | 🟣 opus | 21:12:49 | 21:24:03 | 11m14s | 0k | 26k | 125k | 2.58M | **2.73M** |
| ✅ FIX-K09+K10+K03+K04+K11+K06 implementer (fix) | 🔵 sonnet | 21:24:04 | 21:31:00 | 6m56s | 0k | 8k | 61k | 517k | **588k** |
| ✅ integrate Review | 🟢 haiku | 21:31:01 | 21:52:25 | 21m24s | 0k | 0k | 62k | 6k | **69k** |
| ✅ verifier after review 1 | 🟢 haiku | 21:52:25 | 22:29:15 | 36m49s | 0k | 0k | 63k | 9k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 22:29:16 | 22:29:30 | 0m13s | 0k | 2k | 35k | 35k | **73k** |
| ✅ reviewer round 2 | 🟣 opus | 22:29:30 | 22:30:59 | 1m28s | 0k | 9k | 62k | 392k | **464k** |
| ✅ events T3.34 | 🟢 haiku | 22:30:59 | 22:31:09 | 0m09s | 0k | 1k | 35k | 36k | **73k** |
| ✅ scribe T3.34 | 🟢 haiku | 22:31:10 | 22:31:57 | 0m46s | 0k | 7k | 51k | 273k | **332k** |
| ✅ explainer T3.34 | 🔵 sonnet | 22:31:10 | 22:32:29 | 1m19s | 0k | 10k | 70k | 278k | **359k** |
| ✅ docs check T3.34 1 | 🟢 haiku | 22:32:29 | 22:32:40 | 0m11s | 0k | 0k | 33k | 35k | **69k** |
| ✅ timings T3.34 | 🟢 haiku | 22:32:42 | 22:32:49 | 0m07s | 0k | 0k | 33k | 35k | **69k** |

### 3. ticket-run · 2026-12-21 09:00:53 to 09:41:34 · ⏱️ 40m40s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 09:00:53 | 09:11:34 | 10m41s | 6 |
| Waves | | | not run | 0 |
| Verify | 09:11:34 | 09:41:00 | 29m25s | 2 |
| Review | | | not run | 0 |
| Finish | 09:41:00 | 09:41:34 | 0m34s | 5 |

Tokens of this run: 0k · 26k · 448k · 483k · **959k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.34 | 🟢 haiku | 09:00:53 | 09:03:19 | 2m25s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T3.34 | 🟢 haiku | 09:03:19 | 09:04:15 | 0m56s | 0k | 0k | 33k | 35k | **69k** |
| ✅ outline 2/3 T3.34 | 🟢 haiku | 09:03:19 | 09:06:34 | 3m14s | 0k | 0k | 33k | 35k | **69k** |
| ✅ outline 3/3 T3.34 | 🟢 haiku | 09:03:19 | 09:06:57 | 3m38s | 0k | 1k | 33k | 35k | **69k** |
| ✅ integrator readmes T3.34 | 🔵 sonnet | 09:07:02 | 09:08:25 | 1m23s | 0k | 0k | 33k | 80k | **114k** |
| ✅ follow develop T3.34 | 🟢 haiku | 09:08:27 | 09:11:34 | 3m07s | 0k | 13k | 45k | 35k | **94k** |
| ✅ verifier round 1 | 🟢 haiku | 09:11:34 | 09:40:43 | 29m08s | 0k | 0k | 65k | 9k | **75k** |
| ✅ verdict page 0 | 🟢 haiku | 09:40:43 | 09:41:00 | 0m17s | 0k | 2k | 34k | 35k | **73k** |
| ✅ events T3.34 | 🟢 haiku | 09:41:00 | 09:41:07 | 0m07s | 0k | 0k | 33k | 35k | **69k** |
| ✅ docs check T3.34 1 | 🟢 haiku | 09:41:07 | 09:41:16 | 0m08s | 0k | 0k | 32k | 35k | **68k** |
| ✅ explainer T3.34 (fix links) | 🔵 sonnet | 09:41:16 | 09:41:24 | 0m08s | 0k | 0k | 32k | 40k | **73k** |
| ✅ docs check T3.34 2 | 🟢 haiku | 09:41:24 | 09:41:32 | 0m08s | 0k | 0k | 3k | 64k | **68k** |
| 🔄 integrator finish T3.34 | 🔵 sonnet | 09:41:32 | 09:41:34 | 0m01s | 0k | 0k | 29k | 5k | **35k** |
<!-- /timings -->
