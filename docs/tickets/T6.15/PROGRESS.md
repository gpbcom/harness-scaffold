# 🎫 T6.15: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F7-10](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md)
- [🗃️ E-F7-03](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md)
- [📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📌 REQ-T06-07](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)
- [📝 UC-F7-06 Write the efficiency report of a phase](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [🎚️ Performance](../../specs/05-non-functional/performance.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-22 21:46 | Plan written: 15 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-22 21:56 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-22 23:24 | Integrate (Waves) | runner | ✅ 7 integrated, 0 blocked, not committed |
| 2026-12-22 23:24 | Wave 1: 7 of 7 tasks done | workers | ✅ |
| 2026-12-22 23:24 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-22 23:24 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-22 23:24 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-22 23:24 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-22 23:24 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-22 23:24 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-22 23:24 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-22 23:24 | Wave 7: 1 of 1 tasks done | workers | ✅ |
| 2026-12-22 23:24 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-22 23:24 | Verify 2 | verifier | ✅ passed |
| 2026-12-22 23:24 | Review 1 (full) | reviewer | ✅ 0 blocking, 7 follow-ups |
| 2026-12-22 23:24 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-23 00:16 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-23 00:16 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T6.15` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-22 21:31:48 |
| 🕒 Last activity | 2026-12-23 00:17:12 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h45m23s** |
| 🤖 Time with agents working (sum of runs) | 2h15m43s |
| ⏸️ Time between runs (approvals, fixes) | 29m40s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **14.39M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 32k · 43k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 56k | 1.35M | 2.32M | **3.73M** |
| 🔵 sonnet | 0k | 109k | 937k | 5.36M | **6.41M** |
| 🟣 opus | 0k | 120k | 347k | 3.78M | **4.25M** |
| **All models** | 0k | 286k | 2.64M | 11.47M | **14.39M** |

### 1. ticket-plan · 2026-12-22 21:31:48 to 21:46:44 · ⏱️ 14m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 21:31:48 | 21:32:49 | 1m00s | 3 |
| Check | 21:32:49 | 21:32:56 | 0m07s | 1 |
| Plan | 21:32:56 | 21:46:23 | 13m26s | 1 |
| Write | 21:46:24 | 21:46:44 | 0m20s | 2 |

Tokens of this run: 0k · 114k · 451k · 3.14M · **3.71M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T6.15 | 🟢 haiku | 21:31:48 | 21:31:55 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ claim T6.15 | 🟢 haiku | 21:31:55 | 21:32:01 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ ticket-writer T6.15 | 🔵 sonnet | 21:32:01 | 21:32:49 | 0m47s | 0k | 8k | 73k | 469k | **551k** |
| ✅ check TICKET.md T6.15 | 🟢 haiku | 21:32:49 | 21:32:56 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T6.15 | 🟣 opus | 21:32:56 | 21:46:23 | 13m26s | 0k | 103k | 215k | 2.50M | **2.82M** |
| ✅ plan.py write T6.15 | 🟢 haiku | 21:46:24 | 21:46:28 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T6.15 | 🟢 haiku | 21:46:28 | 21:46:44 | 0m15s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2026-12-22 21:57:29 to 23:35:51 · ⏱️ 1h38m22s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 21:57:29 | 21:58:06 | 0m37s | 4 |
| Waves | 21:58:07 | 22:52:50 | 54m43s | 23 |
| Verify | 22:52:50 | 23:21:56 | 29m06s | 5 |
| Review | 23:21:57 | 23:24:51 | 2m54s | 1 |
| Finish | 23:24:51 | 23:35:51 | 11m00s | 5 |

Tokens of this run: 0k · 160k · 1.84M · 8.04M · **10.04M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.15 | 🟢 haiku | 21:57:29 | 21:57:59 | 0m30s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/3 T6.15 | 🟢 haiku | 21:57:59 | 21:58:05 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 2/3 T6.15 | 🟢 haiku | 21:57:59 | 21:58:05 | 0m05s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 3/3 T6.15 | 🟢 haiku | 21:57:59 | 21:58:06 | 0m06s | 0k | 1k | 32k | 34k | **68k** |
| ✅ K01 test-writer | 🔵 sonnet | 21:58:07 | 21:58:36 | 0m29s | 0k | 3k | 38k | 122k | **164k** |
| ✅ K02 test-writer | 🔵 sonnet | 21:58:08 | 22:00:41 | 2m33s | 0k | 1k | 37k | 162k | **202k** |
| ✅ K03 test-writer | 🔵 sonnet | 21:58:09 | 22:04:59 | 6m50s | 0k | 5k | 45k | 221k | **272k** |
| ✅ K04 test-writer | 🔵 sonnet | 21:58:10 | 22:02:41 | 4m30s | 0k | 8k | 52k | 393k | **453k** |
| ✅ K05 test-writer | 🔵 sonnet | 21:58:11 | 22:03:21 | 5m10s | 0k | 3k | 45k | 221k | **271k** |
| ✅ K06 test-writer | 🔵 sonnet | 21:58:11 | 22:02:32 | 4m20s | 0k | 10k | 64k | 417k | **492k** |
| ✅ K07 test-writer | 🔵 sonnet | 21:58:12 | 22:02:50 | 4m37s | 0k | 10k | 67k | 565k | **642k** |
| ✅ integrate Waves | 🟢 haiku | 22:04:59 | 22:05:18 | 0m19s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K08 implementer | 🔵 sonnet | 22:05:20 | 22:12:59 | 7m39s | 0k | 2k | 41k | 213k | **258k** |
| ✅ K09 implementer | 🔵 sonnet | 22:05:21 | 22:10:32 | 5m11s | 0k | 1k | 36k | 160k | **198k** |
| ✅ K10 implementer | 🔵 sonnet | 22:05:22 | 22:14:06 | 8m44s | 0k | 4k | 45k | 224k | **273k** |
| ✅ integrate Waves | 🟢 haiku | 22:14:06 | 22:14:15 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K11 implementer | 🔵 sonnet | 22:14:16 | 22:20:02 | 5m46s | 0k | 4k | 45k | 316k | **367k** |
| ✅ integrate Waves | 🟢 haiku | 22:20:02 | 22:20:08 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K12 implementer | 🔵 sonnet | 22:20:09 | 22:28:14 | 8m04s | 0k | 5k | 44k | 314k | **364k** |
| ✅ integrate Waves | 🟢 haiku | 22:28:14 | 22:28:21 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K13 implementer | 🔵 sonnet | 22:28:22 | 22:45:40 | 17m18s | 0k | 5k | 50k | 277k | **333k** |
| ✅ integrate Waves | 🟢 haiku | 22:45:40 | 22:45:47 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K14 implementer | 🔵 sonnet | 22:45:48 | 22:45:48 | 0m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ K14 implementer | 🔵 sonnet | 22:46:40 | 22:48:29 | 1m49s | 0k | 4k | 60k | 232k | **298k** |
| ✅ integrate Waves | 🟢 haiku | 22:51:22 | 22:51:30 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K15 doc-writer | 🟢 haiku | 22:51:31 | 22:52:44 | 1m12s | 0k | 13k | 78k | 933k | **1.03M** |
| ✅ integrate Waves | 🟢 haiku | 22:52:44 | 22:52:50 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 22:52:50 | 23:07:25 | 14m34s | 0k | 0k | 70k | 0k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 23:07:26 | 23:07:38 | 0m12s | 0k | 3k | 34k | 34k | **72k** |
| ✅ DOC-PLAN.md scribe (fix) | 🟢 haiku | 23:07:38 | 23:07:44 | 0m06s | 0k | 0k | 37k | 34k | **72k** |
| ✅ verifier round 2 | 🟢 haiku | 23:07:44 | 23:21:44 | 13m59s | 0k | 0k | 69k | 38k | **107k** |
| ✅ verdict page 0 | 🟢 haiku | 23:21:45 | 23:21:56 | 0m11s | 0k | 3k | 37k | 31k | **72k** |
| ✅ reviewer round 1 | 🟣 opus | 23:21:57 | 23:24:51 | 2m54s | 0k | 16k | 131k | 1.29M | **1.43M** |
| ✅ events T6.15 | 🟢 haiku | 23:24:51 | 23:24:58 | 0m07s | 0k | 1k | 34k | 35k | **71k** |
| ✅ scribe T6.15 | 🟢 haiku | 23:24:59 | 23:35:42 | 10m43s | 0k | 7k | 98k | 335k | **441k** |
| ✅ explainer T6.15 | 🔵 sonnet | 23:24:59 | 23:27:38 | 2m39s | 0k | 27k | 145k | 1.01M | **1.19M** |
| ✅ docs check T6.15 1 | 🟢 haiku | 23:35:42 | 23:35:46 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T6.15 | 🟢 haiku | 23:35:47 | 23:35:51 | 0m04s | 0k | 0k | 32k | 34k | **67k** |

### 3. ticket-run · 2026-12-22 23:54:47 to 00:17:12 · ⏱️ 22m25s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 23:54:47 | 23:55:19 | 0m31s | 4 |
| Waves | | | not run | 0 |
| Verify | 23:55:19 | 00:16:52 | 21m32s | 2 |
| Review | | | not run | 0 |
| Finish | 00:16:52 | 00:17:12 | 0m20s | 3 |

Tokens of this run: 0k · 11k · 342k · 293k · **648k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.15 | 🟢 haiku | 23:54:47 | 23:55:13 | 0m26s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T6.15 | 🟢 haiku | 23:55:13 | 23:55:18 | 0m04s | 0k | 0k | 33k | 35k | **69k** |
| ✅ outline 2/3 T6.15 | 🟢 haiku | 23:55:13 | 23:55:18 | 0m05s | 0k | 1k | 33k | 35k | **69k** |
| ✅ outline 3/3 T6.15 | 🟢 haiku | 23:55:13 | 23:55:19 | 0m05s | 0k | 1k | 33k | 35k | **70k** |
| ✅ verifier round 1 | 🟢 haiku | 23:55:19 | 00:16:41 | 21m21s | 0k | 0k | 64k | 9k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 00:16:41 | 00:16:52 | 0m10s | 0k | 3k | 35k | 35k | **73k** |
| ✅ events T6.15 | 🟢 haiku | 00:16:52 | 00:17:00 | 0m07s | 0k | 0k | 33k | 35k | **68k** |
| ✅ docs check T6.15 1 | 🟢 haiku | 00:17:02 | 00:17:05 | 0m03s | 0k | 0k | 32k | 35k | **68k** |
| 🔄 integrator finish T6.15 | 🔵 sonnet | 00:17:06 | 00:17:12 | 0m05s | 0k | 0k | 40k | 35k | **76k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/module/rule/efficiency/epic/check/check.py`, `tests/module/rule/efficiency/epic/check/test_check.py` | `lever_ids(previous)` takes every table row of the previous report whose first cell is any epic lever ID, in any section. If the previous report has a follow-up table citing its own previous epic's levers (LV-E3.1-xx inside E3.2's Rework), E3.3 is then asked to follow those up as well, and this can keep going down the epics. Take only the rows of the Levers section, and only IDs whose scope is the previous epic. Add a test with a previous report that cites an older epic's lever in a table row. |
| `src/hscaffold/module/rule/efficiency/check/check.py`, `tests/module/rule/efficiency/epic/check/test_check.py` | The hyphenated-ID pattern strips only 'EFFICIENCY-E3' from a plain-prose 'EFFICIENCY-E3.1.md' (for example a Sources line naming the previous epic's report). That leaves '.1', so FIGURE reads the figure '1' and reports it as unknown when no fact is 1. Phase report names (EFFICIENCY-P2.md) are not affected. Strip the epic report file name, or 'E<n>.<m>' after a hyphen, before the hyphenated-ID pattern, and pin it in a test. |
| `tests/module/rule/efficiency/epic/collect/test_collect.py` | `test_a_done_epic_whose_report_is_missing_holds_no_later_ticket` judges the start rule on a repository that has no epic in its roadmap. It shows the start rule ignores efficiency files in general, not that a done epic without its `EFFICIENCY-E` file holds nothing. Build the roadmap with a done epic (all its tickets merged), leave out its report, and assert READY with no reasons. |
| `tests/module/rule/efficiency/epic/writing/test_writing.py`, `tests/module/rule/efficiency/epic/writing/helpers.py` | AC 2 is proven with a stand-in `EpicFactsReader` that returns fixed facts. Add one test that runs a real `EpicFactsReader` over a roadmap with PROGRESS.md timings and a real done repository, then `EpicReportWriting` with the stand-in analyst, and asserts that the report is written and that `EpicReportCheck.check` passes on it. |
| `src/hscaffold/module/rule/README.md` | The new 'How it works' bullet says the facts of an epic are 'read from the roadmap rows of its tickets, as counts and identifiers'. They are also read from each ticket's PROGRESS.md and the done check. The same bullet says 'an epic report never holds a ticket of its own', which no code enforces. Say where the facts come from, and drop the sentence or make clear it is a convention of the report. |
| `src/hscaffold/module/rule/efficiency/report/report.py` | `EfficiencyReportFile` and its methods still describe 'the report of a phase' and FILE_NAME '{phase}', but they now also write `EFFICIENCY-E<n>.<m>.md`. Change the docstrings to say a phase or an epic. |
| `src/hscaffold/model/module/rule/efficiency/epic/epic.py`, `src/hscaffold/model/module/rule/efficiency/phase/phase.py`, `src/hscaffold/module/rule/efficiency/epic/writing/writing.py`, `src/hscaffold/module/rule/efficiency/writing/writing.py` | `EpicFacts` repeats the validators of `PhaseFacts` (tickets, duplicate ticket, host-available), and `EpicReportWriting.write` repeats the not-done guard, the findings printing and the write of the phase flow. Consider a shared base for the facts of a scope and for the write-check-keep step. |
