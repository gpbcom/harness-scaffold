# 🎫 T3.18: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📏 BR-F5-01 Nothing is built before a person approves the plan](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📜 D34 Bootstrap harness copied from the source project](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📌 REQ-T13-10 Every harness command is a skill of each AI coding tool](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-11 20:43 | Plan written: 15 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 21:44 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-12 13:58 | No task owned tests/harness/workflows/events/test_scripted_event_rows.py: given to K01 | test-writer | ➕ added |
| 2026-12-12 13:58 | No task owned tests/harness/workflows/plan_fixes/test_plan_fix_round.py: given to K01 | test-writer | ➕ added |
| 2026-12-12 13:58 | No task owned tests/harness/workflows/test_plan_facts_and_interfaces.py: given to K01 | test-writer | ➕ added |
| 2026-12-12 13:58 | No task owned tests/harness/workflows/unreported/test_unreported_runner_steps.py: given to K01 | test-writer | ➕ added |
| 2026-12-12 14:12 | Integrate (Waves) | runner | ✅ 7 integrated, 0 blocked, not committed |
| 2026-12-12 14:12 | Wave 1: 7 of 7 tasks done | workers | ✅ |
| 2026-12-12 14:12 | Wave 2: 1 blocking file(s) sent to their owners: tests/harness/check_plan/approvals/test_approval_guard.py | workers | 🔁 |
| 2026-12-12 14:12 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-12 14:12 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-12 14:12 | Wave 2: 5 of 5 tasks done | workers | ✅ |
| 2026-12-12 14:12 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-12 14:12 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-12 14:12 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-12 14:12 | Verify 1 | verifier | ❌ 3 failures |
| 2026-12-12 14:12 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-12 14:12 | Verify 2 | verifier | ❌ 1 failures |
| 2026-12-12 14:12 | Verify: tests/harness/workflows/plan_fixes/test_plan_fix_round.py blocked FIX-K01+K02+K03+K04+K05+K06+K07 and no task owned it: given to FIX-K01+K02+K03+K04+K05+K06+K07, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-12 14:12 | Verify: tests/harness/workflows/test_plan_facts_and_interfaces.py blocked FIX-K01+K02+K03+K04+K05+K06+K07 and no task owned it: given to FIX-K01+K02+K03+K04+K05+K06+K07, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-12 14:12 | Verify: tests/harness/workflows/events/test_scripted_event_rows.py blocked FIX-K01+K02+K03+K04+K05+K06+K07 and no task owned it: given to FIX-K01+K02+K03+K04+K05+K06+K07, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-12 14:12 | Verify: tests/harness/workflows/unreported/test_unreported_runner_steps.py blocked FIX-K01+K02+K03+K04+K05+K06+K07 and no task owned it: given to FIX-K01+K02+K03+K04+K05+K06+K07, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-12 14:12 | Verify 3 | verifier | ✅ passed |
| 2026-12-12 14:12 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 5 follow-ups |
| 2026-12-12 14:12 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-12 14:12 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 2 follow-ups |
| 2026-12-12 14:12 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-12 14:19 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-12 14:19 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T3.18` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-11 20:16:48 |
| 🕒 Last activity | 2026-12-12 14:20:23 |
| ⏱️ **Overall ticket time** (first start to last activity) | **18h03m34s** |
| 🤖 Time with agents working (sum of runs) | 1h07m38s |
| ⏸️ Time between runs (approvals, fixes) | 16h55m56s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **15.72M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 32k · 83k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 111k | 1.40M | 2.52M | **4.03M** |
| 🔵 sonnet | 0k | 121k | 1.11M | 6.14M | **7.37M** |
| 🟣 opus | 0k | 96k | 323k | 3.91M | **4.33M** |
| **All models** | 0k | 330k | 2.83M | 12.56M | **15.72M** |

### 1. ticket-plan · 2026-12-11 20:16:48 to 20:43:44 · ⏱️ 26m56s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:16:48 | 20:20:35 | 3m46s | 2 |
| Check | 20:20:35 | 20:20:53 | 0m18s | 1 |
| Plan | 20:20:54 | 20:33:45 | 12m50s | 1 |
| Write | 20:33:45 | 20:43:44 | 9m59s | 2 |

Tokens of this run: 0k · 142k · 459k · 3.50M · **4.10M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T3.18 | 🟢 haiku | 20:16:48 | 20:16:53 | 0m05s | 0k | 0k | 30k | 32k | **62k** |
| ✅ ticket-writer T3.18 | 🔵 sonnet | 20:16:59 | 20:20:35 | 3m35s | 0k | 7k | 77k | 552k | **638k** |
| ✅ check TICKET.md T3.18 | 🟢 haiku | 20:20:35 | 20:20:53 | 0m18s | 0k | 0k | 30k | 32k | **63k** |
| ✅ planner T3.18 | 🟣 opus | 20:20:54 | 20:33:45 | 12m50s | 0k | 80k | 154k | 2.53M | **2.77M** |
| ✅ scribe T3.18 | 🟢 haiku | 20:33:45 | 20:38:47 | 5m02s | 0k | 52k | 134k | 314k | **502k** |
| ✅ check PLAN.md T3.18 | 🟢 haiku | 20:38:48 | 20:43:44 | 4m55s | 0k | 1k | 31k | 33k | **66k** |

### 2. ticket-run · 2026-12-12 13:38:13 to 14:14:07 · ⏱️ 35m54s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 13:38:13 | 13:38:43 | 0m30s | 4 |
| Waves | 13:38:43 | 13:48:44 | 10m00s | 23 |
| Verify | 13:48:45 | 14:05:17 | 16m32s | 12 |
| Review | 14:05:17 | 14:11:55 | 6m38s | 6 |
| Finish | 14:11:56 | 14:14:07 | 2m11s | 5 |

Tokens of this run: 0k · 175k · 2.08M · 8.71M · **10.97M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.18 | 🟢 haiku | 13:38:13 | 13:38:36 | 0m23s | 0k | 3k | 34k | 34k | **72k** |
| ✅ outline 1/3 T3.18 | 🟢 haiku | 13:38:36 | 13:38:42 | 0m06s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 2/3 T3.18 | 🟢 haiku | 13:38:36 | 13:38:42 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 3/3 T3.18 | 🟢 haiku | 13:38:36 | 13:38:43 | 0m06s | 0k | 1k | 31k | 33k | **66k** |
| ✅ K01 test-writer | 🔵 sonnet | 13:38:43 | 13:39:12 | 0m28s | 0k | 3k | 39k | 115k | **159k** |
| ✅ K02 test-writer | 🔵 sonnet | 13:38:43 | 13:39:44 | 1m00s | 0k | 5k | 44k | 297k | **347k** |
| ✅ K03 test-writer | 🔵 sonnet | 13:38:44 | 13:39:23 | 0m39s | 0k | 4k | 45k | 164k | **215k** |
| ✅ K04 test-writer | 🔵 sonnet | 13:38:44 | 13:39:34 | 0m50s | 0k | 6k | 55k | 278k | **339k** |
| ✅ K05 test-writer | 🔵 sonnet | 13:38:44 | 13:39:05 | 0m20s | 0k | 1k | 37k | 114k | **153k** |
| ✅ K06 test-writer | 🔵 sonnet | 13:38:44 | 13:39:36 | 0m52s | 0k | 5k | 51k | 319k | **376k** |
| ✅ K07 test-writer | 🔵 sonnet | 13:38:44 | 13:39:51 | 1m06s | 0k | 4k | 40k | 206k | **252k** |
| ✅ integrate Waves | 🟢 haiku | 13:39:52 | 13:39:59 | 0m07s | 0k | 0k | 30k | 32k | **64k** |
| ✅ K08 implementer | 🔵 sonnet | 13:40:00 | 13:41:25 | 1m25s | 0k | 5k | 42k | 251k | **300k** |
| ✅ K09 implementer | 🔵 sonnet | 13:40:00 | 13:41:00 | 1m00s | 0k | 4k | 44k | 216k | **266k** |
| ✅ K10 implementer | 🔵 sonnet | 13:40:00 | 13:41:17 | 1m16s | 0k | 3k | 42k | 214k | **260k** |
| ✅ K13 implementer | 🔵 sonnet | 13:40:00 | 13:42:13 | 2m12s | 0k | 9k | 52k | 332k | **393k** |
| ❌ K14 implementer | 🔵 sonnet | 13:40:00 | 13:41:31 | 1m30s | 0k | 6k | 46k | 261k | **314k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 13:42:34 | 13:42:53 | 0m19s | 0k | 1k | 33k | 115k | **149k** |
| ✅ integrate Waves | 🟢 haiku | 13:42:53 | 13:42:59 | 0m05s | 0k | 0k | 30k | 32k | **64k** |
| ✅ K14 implementer | 🔵 sonnet | 13:43:00 | 13:44:35 | 1m35s | 0k | 6k | 48k | 319k | **374k** |
| ✅ integrate Waves | 🟢 haiku | 13:44:52 | 13:44:59 | 0m07s | 0k | 0k | 30k | 32k | **64k** |
| ✅ K11 implementer | 🔵 sonnet | 13:44:59 | 13:46:08 | 1m08s | 0k | 7k | 55k | 419k | **482k** |
| ✅ integrate Waves | 🟢 haiku | 13:46:24 | 13:46:30 | 0m05s | 0k | 0k | 31k | 33k | **64k** |
| ✅ K12 implementer | 🔵 sonnet | 13:46:30 | 13:47:48 | 1m17s | 0k | 7k | 59k | 429k | **497k** |
| ✅ integrate Waves | 🟢 haiku | 13:47:48 | 13:47:53 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K15 doc-writer | 🟢 haiku | 13:47:54 | 13:48:38 | 0m44s | 0k | 6k | 53k | 598k | **659k** |
| ✅ integrate Waves | 🟢 haiku | 13:48:39 | 13:48:44 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier round 1 | 🟢 haiku | 13:48:45 | 13:52:33 | 3m48s | 0k | 1k | 38k | 68k | **108k** |
| ✅ verdict page 0 | 🟢 haiku | 13:52:33 | 13:52:48 | 0m15s | 0k | 4k | 35k | 33k | **73k** |
| ✅ FIX-K03+K01+K02+K04+K05+K06+K07 test-writer (fix) | 🔵 sonnet | 13:52:49 | 13:53:07 | 0m17s | 0k | 1k | 37k | 119k | **157k** |
| ✅ integrate Verify | 🟢 haiku | 13:53:07 | 13:53:12 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier round 2 | 🟢 haiku | 13:53:12 | 13:56:27 | 3m15s | 0k | 0k | 32k | 73k | **106k** |
| ✅ verdict page 0 | 🟢 haiku | 13:56:27 | 13:56:40 | 0m12s | 0k | 3k | 34k | 33k | **71k** |
| ❌ FIX-K01+K02+K03+K04+K05+K06+K07 test-writer (fix) | 🔵 sonnet | 13:56:40 | 13:58:38 | 1m58s | 0k | 2k | 37k | 205k | **245k** |
| ✅ adopt Verify | 🟢 haiku | 13:58:39 | 13:58:44 | 0m04s | 0k | 0k | 31k | 33k | **66k** |
| ✅ FIX-K01+K02+K03+K04+K05+K06+K07 test-writer (fix) | 🔵 sonnet | 13:58:44 | 14:01:39 | 2m55s | 0k | 5k | 62k | 465k | **534k** |
| ✅ integrate Verify | 🟢 haiku | 14:01:39 | 14:01:44 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier round 3 | 🟢 haiku | 14:01:44 | 14:05:06 | 3m21s | 0k | 0k | 31k | 73k | **105k** |
| ✅ verdict page 0 | 🟢 haiku | 14:05:07 | 14:05:17 | 0m10s | 0k | 2k | 33k | 33k | **69k** |
| ✅ reviewer round 1 | 🟣 opus | 14:05:17 | 14:07:10 | 1m52s | 0k | 12k | 118k | 1.10M | **1.23M** |
| ✅ FIX-K10+K03 implementer (fix) | 🔵 sonnet | 14:07:10 | 14:07:27 | 0m17s | 0k | 1k | 38k | 124k | **164k** |
| ✅ integrate Review | 🟢 haiku | 14:07:41 | 14:07:46 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier after review 1 | 🟢 haiku | 14:07:46 | 14:11:07 | 3m20s | 0k | 0k | 31k | 73k | **105k** |
| ✅ verdict page 0 | 🟢 haiku | 14:11:07 | 14:11:18 | 0m10s | 0k | 2k | 33k | 33k | **69k** |
| ✅ reviewer round 2 | 🟣 opus | 14:11:18 | 14:11:55 | 0m37s | 0k | 4k | 50k | 277k | **332k** |
| ✅ events T3.18 | 🟢 haiku | 14:11:56 | 14:12:07 | 0m11s | 0k | 3k | 35k | 34k | **73k** |
| ✅ scribe T3.18 | 🟢 haiku | 14:12:07 | 14:12:33 | 0m25s | 0k | 5k | 47k | 205k | **257k** |
| ✅ explainer T3.18 | 🔵 sonnet | 14:12:07 | 14:13:58 | 1m50s | 0k | 18k | 80k | 571k | **670k** |
| ✅ docs check T3.18 1 | 🟢 haiku | 14:13:58 | 14:14:02 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ timings T3.18 | 🟢 haiku | 14:14:03 | 14:14:07 | 0m04s | 0k | 0k | 31k | 33k | **65k** |

### 3. ticket-run · 2026-12-12 14:15:35 to 14:20:23 · ⏱️ 4m47s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:15:35 | 14:16:02 | 0m27s | 4 |
| Waves | | | not run | 0 |
| Verify | 14:16:03 | 14:19:52 | 3m49s | 2 |
| Review | | | not run | 0 |
| Finish | 14:19:52 | 14:20:23 | 0m30s | 3 |

Tokens of this run: 0k · 11k · 292k · 349k · **653k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.18 | 🟢 haiku | 14:15:35 | 14:15:56 | 0m21s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T3.18 | 🟢 haiku | 14:15:56 | 14:16:02 | 0m05s | 0k | 1k | 32k | 33k | **66k** |
| ✅ outline 2/3 T3.18 | 🟢 haiku | 14:15:56 | 14:16:01 | 0m04s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 3/3 T3.18 | 🟢 haiku | 14:15:56 | 14:16:02 | 0m06s | 0k | 1k | 32k | 33k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 14:16:03 | 14:19:41 | 3m38s | 0k | 0k | 31k | 74k | **106k** |
| ✅ verdict page 0 | 🟢 haiku | 14:19:42 | 14:19:52 | 0m10s | 0k | 2k | 33k | 33k | **70k** |
| ✅ events T3.18 | 🟢 haiku | 14:19:52 | 14:19:57 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T3.18 1 | 🟢 haiku | 14:19:57 | 14:20:00 | 0m03s | 0k | 0k | 31k | 33k | **65k** |
| ✅ integrator finish T3.18 | 🔵 sonnet | 14:20:01 | 14:20:23 | 0m21s | 0k | 0k | 32k | 39k | **71k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `.claude/scripts/bootstrap_harness/hooks/approval_guard/approval_guard.py`, `tests/harness/check_plan/approvals/test_approval_guard.py` | The guard refuses the approval line when it is written through Edit, Write or MultiEdit, but not through Bash (for example `sed -i`, `python3 -c`, or `echo >>` on a `PLAN.md`). Consider denying a subagent's Bash command that both names `docs/tickets/T*/PLAN.md` and holds `🟢 Approved`, with a test. |
| `tests/harness/workflows/test_plan_facts_and_interfaces.py`, `tests/harness/workflows/plan_fixes/test_plan_fix_round.py` | Four existing workflow tests were changed. `test_the_pinned_interface_reaches_both_briefs` was replaced by a weaker check, because the scribe no longer writes the plan. The change cannot be avoided, but it departs from AC 7 as written, so record it in IMPLEMENTATION.md as a decision. The folding of the interface into the brief is still covered by `test_answer_waves.py` and `test_page_writer.py`. |
| `.claude/scripts/bootstrap_harness/plans/answers/planner_answer.py` | `WORKERS` is declared but never used: `SCHEMA` repeats the agent enum as a literal. Use `list(WORKERS)` in `SCHEMA`, or drop the constant. |
| `.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py` | `write()` computes `AnswerWaves.graph` twice and needs two `type: ignore` comments. Have `text()` return, or reuse, the graph it already computed, and narrow `tasks` once. |
| `tests/harness/check_plan/approvals/test_approval_guard.py`, `tests/harness/check_plan/answers/test_answer_waves.py` | Both files hold module-level helper functions and constants. The scanners accept them, but moving them into the test class (as K03, K04 and K06 did) would match the other new test files. |
| `tests/harness/workflows/events/test_scripted_event_rows.py`, `tests/harness/workflows/plan_fixes/test_plan_fix_round.py`, `tests/harness/workflows/test_plan_facts_and_interfaces.py`, `tests/harness/workflows/unreported/test_unreported_runner_steps.py`, `docs/tickets/T3.18/IMPLEMENTATION.md` | The ticket changes four existing workflow-simulator tests so that they script the engine-written plan (`plan.py write`). AC 7 says the existing tests pass 'as they are'. In IMPLEMENTATION.md, write down why each of these tests had to change: each one scripted the agent writing PLAN.md, which UC-F5-02 now forbids. The person can then accept that reading of AC 7 explicitly. |
| `tests/harness/check_plan/answers/test_answer_journal.py` | `test_every_planner_label_of_the_workflow_is_accepted` finds the labels with the regex ``label: `(planner[^`]*)` ``. If a later edit adds a planner agent whose label is not written as a template literal with that exact spacing, the regex will not find it and the test will not catch the drift. Matching on `agentType: 'planner'` and then reading that entry's label would make the test sturdier. |
