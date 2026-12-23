# 🎫 T3.33: Wording rules and measurable quality words, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md)
- [📏 BR-F4-09](../../specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md)
- [📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [🗃️ E-F4-06 Clarification question](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-19 18:26 | Plan written: 15 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-19 18:30 | Plan fixed: 16 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-19 18:39 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-19 21:54 | Integrate (Waves) | runner | ✅ 7 integrated, 0 blocked, not committed |
| 2026-12-19 21:54 | Wave 1: 7 of 7 tasks done | workers | ✅ |
| 2026-12-19 21:54 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-19 21:54 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-19 21:54 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-19 21:54 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-19 21:54 | Wave 4: 3 of 3 tasks done | workers | ✅ |
| 2026-12-19 21:54 | Wave 5: 1 blocking file(s) sent to their owners: tests/module/spec/wording/test_behaviour.py | workers | 🔁 |
| 2026-12-19 21:54 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 21:54 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 21:54 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 21:54 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-19 21:54 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-19 21:54 | Verify 2 | verifier | ✅ passed |
| 2026-12-19 21:54 | Review 1 (full) | reviewer | ✅ 0 blocking, 7 follow-ups |
| 2026-12-19 21:54 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-21 09:00 | The person reviewed the code and approved the push | 👤 person | 🟢 |
| 2026-12-21 09:37 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-21 09:37 | develop moved: src/hscaffold/module/spec/README.md merged with it, both sides kept (L-126) | integrator | ✅ |
| 2026-12-21 09:37 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/command/spec/spec.py src/hscaffold/model/core/config/spec/config.py tests/module/spec/wording/test_behaviour.py | hscaffold spec check does not run WordingCheck or MeasureCheck yet, and harness.yaml has no specs.checks or specs.wording key. Criterion 8 is shown only at module level, through SpecCheck(checks=WordingSelection().checks([...])). This was agreed in the approved plan because T3.37 holds SpecsConfig and command/spec/spec.py. Once T3.37 releases those files, a ticket should add the optional keys (D47: absent means today's behaviour), pass WordingSelection(...).checks(specs.checks) to SpecCheck in the command, and add a test through the command. Wiring them, and owner: a later P3 ticket after T3.37. |
| src/hscaffold/module/spec/wording/README.md | Business logic says 'The words are data, so a project may change them', but only the engine's shipped app.yaml is read, so a project cannot change them yet. The Overview says the clarification flow 'runs them', but no command passes them to it. The findings table gives the placeholder one option, while the code also offers 'Link an open question instead'. Reword these three places to match the code. The Status note and the Configuration section already say it correctly (owner K14). |
| src/hscaffold/model/module/spec/README.md | In the Structure tree, the 'template/' entry was changed to '├──' but its children still start with four spaces instead of '│   '. Redraw the connectors so that wording/ comes last (owner K15). |
| tests/convention/scanner/prose/british_spelling.py src/hscaffold/module/spec/wording/wording.py src/hscaffold/module/spec/wording/measure/measure.py src/hscaffold/module/spec/wording/selection/selection.py | The british-english scanner wrongly flags the identifier 'catalog' when an Args or Attributes entry writes it as 'catalog (', so the docstrings use 'catalog(Optional[WordingCatalog])' with no space. Teach the scanner that the first token of an Args or Attributes entry is code, then restore the standard 'catalog (Optional[WordingCatalog])' form (owners K11, K12, K13). |
| src/hscaffold/module/spec/wording/statement/statement.py src/hscaffold/module/spec/wording/measure/measure.py | _clean logs at DEBUG for every prose line of every page, words logs for every statement, and _first_word logs every statement text with %r. On a full specification corpus this floods the DEBUG log. Mark these helpers with '- Runs for every event: counted by statements/questions.' and drop their per-call logs (owners K10, K12). |
| src/hscaffold/module/spec/wording/measure/measure.py tests/module/spec/wording/measure/test_measure.py | Any digit in a statement counts as a measure, so 'The tool is fast (see section 2).' is not asked about. Consider requiring a match of the TARGET pattern (a number with a unit or %) instead of any digit, and add that case to the parametrised no-finding/finding tests (owner K12). |
| src/hscaffold/module/spec/wording/wording.py src/hscaffold/module/spec/wording/measure/measure.py | Both checks hold the same lazy 'if self.catalog is None: self.catalog = WordingCatalogSection().catalog()' plus the same reader setup. A small shared base between SemanticCheck and the two checks would hold it once (owners K11, K12). |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T3.33` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-19 17:58:11 |
| 🕒 Last activity | 2026-12-21 09:38:30 |
| ⏱️ **Overall ticket time** (first start to last activity) | **39h40m18s** |
| 🤖 Time with agents working (sum of runs) | 4h25m16s |
| ⏸️ Time between runs (approvals, fixes) | 35h15m02s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **18.58M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 65k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 95k | 1.66M | 3.65M | **5.41M** |
| 🔵 sonnet | 0k | 113k | 1.07M | 7.26M | **8.45M** |
| 🟣 opus | 0k | 131k | 332k | 4.26M | **4.72M** |
| **All models** | 0k | 340k | 3.06M | 15.18M | **18.58M** |

### 1. ticket-plan · 2026-12-19 17:58:11 to 18:30:39 · ⏱️ 32m28s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 17:58:11 | 18:03:06 | 4m55s | 3 |
| Check | 18:03:07 | 18:14:36 | 11m29s | 2 |
| Plan | 18:14:37 | 18:25:07 | 10m29s | 1 |
| Write | 18:25:07 | 18:30:39 | 5m32s | 5 |

Tokens of this run: 0k · 128k · 502k · 3.54M · **4.17M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T3.33 | 🟢 haiku | 17:58:11 | 17:58:18 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ claim T3.33 | 🟢 haiku | 17:58:21 | 18:00:27 | 2m06s | 0k | 0k | 32k | 34k | **66k** |
| ✅ ticket-writer T3.33 | 🔵 sonnet | 18:00:28 | 18:03:06 | 2m38s | 0k | 7k | 62k | 569k | **639k** |
| ✅ check TICKET.md T3.33 | 🟢 haiku | 18:03:07 | 18:13:07 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ check TICKET.md T3.33 | 🟢 haiku | 18:13:07 | 18:14:36 | 1m29s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T3.33 | 🟣 opus | 18:14:37 | 18:25:07 | 10m29s | 0k | 79k | 131k | 2.11M | **2.32M** |
| ✅ plan.py write T3.33 | 🟢 haiku | 18:25:07 | 18:25:12 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T3.33 | 🟢 haiku | 18:25:13 | 18:26:15 | 1m01s | 0k | 1k | 34k | 35k | **70k** |
| ✅ planner fix T3.33 | 🟣 opus | 18:26:15 | 18:30:18 | 4m02s | 0k | 36k | 79k | 618k | **735k** |
| ✅ plan.py write fix T3.33 | 🟢 haiku | 18:30:18 | 18:30:23 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md fix T3.33 | 🟢 haiku | 18:30:24 | 18:30:39 | 0m14s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2026-12-19 18:40:52 to 21:56:04 · ⏱️ 3h15m11s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 18:40:52 | 18:42:13 | 1m20s | 4 |
| Waves | 18:42:14 | 20:48:41 | 2h06m26s | 25 |
| Verify | 20:48:42 | 21:51:43 | 1h03m00s | 7 |
| Review | 21:51:43 | 21:54:03 | 2m20s | 1 |
| Finish | 21:54:03 | 21:56:04 | 2m00s | 5 |

Tokens of this run: 0k · 184k · 2.10M · 11.12M · **13.40M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.33 | 🟢 haiku | 18:40:52 | 18:41:55 | 1m02s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T3.33 | 🟢 haiku | 18:41:55 | 18:42:07 | 0m12s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T3.33 | 🟢 haiku | 18:41:55 | 18:42:13 | 0m18s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 3/3 T3.33 | 🟢 haiku | 18:41:55 | 18:42:02 | 0m07s | 0k | 1k | 33k | 34k | **69k** |
| ✅ K01 test-writer | 🔵 sonnet | 18:42:14 | 18:47:19 | 5m04s | 0k | 5k | 42k | 173k | **221k** |
| ✅ K02 test-writer | 🔵 sonnet | 18:42:14 | 18:48:49 | 6m34s | 0k | 3k | 39k | 123k | **166k** |
| ✅ K03 test-writer | 🔵 sonnet | 18:42:15 | 18:47:14 | 4m59s | 0k | 3k | 41k | 254k | **299k** |
| ✅ K04 test-writer | 🔵 sonnet | 18:42:15 | 18:44:08 | 1m53s | 0k | 9k | 57k | 471k | **539k** |
| ✅ K05 test-writer | 🔵 sonnet | 18:42:15 | 18:44:48 | 2m32s | 0k | 5k | 59k | 469k | **535k** |
| ✅ K06 test-writer | 🔵 sonnet | 18:42:16 | 18:46:39 | 4m23s | 0k | 6k | 48k | 416k | **471k** |
| ✅ K07 test-writer | 🔵 sonnet | 18:42:16 | 18:45:40 | 3m23s | 0k | 6k | 53k | 496k | **556k** |
| ✅ integrate Waves | 🟢 haiku | 18:48:49 | 18:49:40 | 0m51s | 0k | 0k | 32k | 35k | **68k** |
| ✅ K08 implementer | 🔵 sonnet | 18:49:41 | 18:52:00 | 2m18s | 0k | 6k | 53k | 334k | **394k** |
| ✅ K10 implementer | 🔵 sonnet | 18:49:41 | 18:53:22 | 3m41s | 0k | 5k | 45k | 313k | **364k** |
| ✅ integrate Waves | 🟢 haiku | 18:55:23 | 19:19:47 | 24m23s | 0k | 0k | 62k | 6k | **69k** |
| ✅ K09 implementer | 🔵 sonnet | 19:19:48 | 19:21:41 | 1m53s | 0k | 4k | 45k | 274k | **323k** |
| ✅ K15 doc-writer | 🟢 haiku | 19:19:49 | 19:21:20 | 1m30s | 0k | 12k | 75k | 742k | **829k** |
| ✅ integrate Waves | 🟢 haiku | 19:30:40 | 19:49:18 | 18m38s | 0k | 0k | 63k | 6k | **69k** |
| ✅ K11 implementer | 🔵 sonnet | 19:49:20 | 19:54:35 | 5m15s | 0k | 11k | 63k | 864k | **939k** |
| ✅ K12 implementer | 🔵 sonnet | 19:49:21 | 19:59:09 | 9m48s | 0k | 10k | 56k | 738k | **805k** |
| ✅ K16 doc-writer | 🟢 haiku | 19:49:21 | 19:51:11 | 1m49s | 0k | 5k | 59k | 346k | **411k** |
| ✅ integrate Waves | 🟢 haiku | 20:00:29 | 20:22:26 | 21m57s | 0k | 0k | 62k | 6k | **69k** |
| ❌ K13 implementer | 🔵 sonnet | 20:22:27 | 20:25:31 | 3m03s | 0k | 5k | 57k | 592k | **655k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 20:26:47 | 20:27:31 | 0m43s | 0k | 3k | 50k | 287k | **341k** |
| ✅ integrate Waves | 🟢 haiku | 20:27:31 | 20:27:48 | 0m17s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K13 implementer | 🔵 sonnet | 20:27:49 | 20:31:05 | 3m15s | 0k | 3k | 45k | 271k | **321k** |
| ✅ integrate Waves | 🟢 haiku | 20:32:15 | 20:46:00 | 13m44s | 0k | 0k | 62k | 6k | **69k** |
| ✅ K14 doc-writer | 🟢 haiku | 20:46:01 | 20:48:25 | 2m23s | 0k | 15k | 65k | 1.33M | **1.41M** |
| ✅ integrate Waves | 🟢 haiku | 20:48:26 | 20:48:41 | 0m14s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 20:48:42 | 21:01:34 | 12m51s | 0k | 1k | 63k | 9k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 21:01:34 | 21:01:53 | 0m18s | 0k | 3k | 36k | 35k | **75k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 21:01:54 | 21:07:23 | 5m29s | 0k | 1k | 34k | 81k | **117k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 21:01:54 | 21:07:26 | 5m31s | 0k | 0k | 34k | 81k | **117k** |
| ✅ integrate Verify | 🟢 haiku | 21:07:27 | 21:07:57 | 0m29s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 2 | 🟢 haiku | 21:07:58 | 21:51:27 | 43m29s | 0k | 0k | 67k | 4k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 21:51:28 | 21:51:43 | 0m14s | 0k | 2k | 35k | 35k | **73k** |
| ✅ reviewer round 1 | 🟣 opus | 21:51:43 | 21:54:03 | 2m20s | 0k | 15k | 120k | 1.53M | **1.67M** |
| ✅ events T3.33 | 🟢 haiku | 21:54:03 | 21:54:18 | 0m14s | 0k | 1k | 35k | 36k | **73k** |
| ✅ scribe T3.33 | 🟢 haiku | 21:54:19 | 21:54:48 | 0m29s | 0k | 6k | 52k | 135k | **195k** |
| ✅ explainer T3.33 | 🔵 sonnet | 21:54:19 | 21:55:43 | 1m24s | 0k | 10k | 71k | 290k | **372k** |
| ✅ docs check T3.33 1 | 🟢 haiku | 21:55:43 | 21:55:54 | 0m10s | 0k | 0k | 33k | 35k | **69k** |
| ✅ timings T3.33 | 🟢 haiku | 21:55:56 | 21:56:04 | 0m07s | 0k | 0k | 33k | 35k | **69k** |

### 3. ticket-run · 2026-12-21 09:00:53 to 09:38:30 · ⏱️ 37m36s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 09:00:53 | 09:08:49 | 7m55s | 6 |
| Waves | | | not run | 0 |
| Verify | 09:08:49 | 09:37:46 | 28m56s | 2 |
| Review | | | not run | 0 |
| Finish | 09:37:46 | 09:38:30 | 0m44s | 5 |

Tokens of this run: 0k · 27k · 460k · 512k · **999k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.33 | 🟢 haiku | 09:00:53 | 09:05:37 | 4m43s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T3.33 | 🟢 haiku | 09:05:37 | 09:06:35 | 0m58s | 0k | 0k | 33k | 35k | **69k** |
| ✅ outline 2/3 T3.33 | 🟢 haiku | 09:05:37 | 09:06:44 | 1m06s | 0k | 1k | 33k | 35k | **69k** |
| ✅ outline 3/3 T3.33 | 🟢 haiku | 09:05:37 | 09:06:26 | 0m48s | 0k | 1k | 33k | 35k | **69k** |
| ✅ integrator readmes T3.33 | 🔵 sonnet | 09:06:44 | 09:07:46 | 1m02s | 0k | 0k | 40k | 114k | **155k** |
| ✅ follow develop T3.33 | 🟢 haiku | 09:07:46 | 09:08:49 | 1m02s | 0k | 13k | 45k | 35k | **94k** |
| ✅ verifier round 1 | 🟢 haiku | 09:08:49 | 09:37:32 | 28m43s | 0k | 0k | 65k | 9k | **75k** |
| ✅ verdict page 0 | 🟢 haiku | 09:37:32 | 09:37:46 | 0m13s | 0k | 2k | 34k | 35k | **72k** |
| ✅ events T3.33 | 🟢 haiku | 09:37:46 | 09:38:00 | 0m14s | 0k | 0k | 33k | 35k | **69k** |
| ✅ docs check T3.33 1 | 🟢 haiku | 09:38:00 | 09:38:08 | 0m08s | 0k | 0k | 32k | 35k | **68k** |
| ✅ explainer T3.33 (fix links) | 🔵 sonnet | 09:38:08 | 09:38:18 | 0m09s | 0k | 0k | 38k | 34k | **73k** |
| ✅ docs check T3.33 2 | 🟢 haiku | 09:38:18 | 09:38:28 | 0m09s | 0k | 0k | 3k | 64k | **68k** |
| 🔄 integrator finish T3.33 | 🔵 sonnet | 09:38:28 | 09:38:30 | 0m01s | 0k | 0k | 29k | 5k | **35k** |
<!-- /timings -->
