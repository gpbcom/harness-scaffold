# 🎫 T9.17: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)
- [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)
- [📏 BR-F5-10: Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📝 UC-F5-04: Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📌 REQ-T06-16: Agent kinds routed to several AI coding tools](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)
- [📌 REQ-T05-10: One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)
- [📜 D43: Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [Configuration](../../technical/configuration.md#orchestrator)
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
|---|---|---|---|
| 2026-12-29 12:32 | Plan written: 13 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-29 19:42 | No task owned tests/engine/orchestrator/run/agent/exception/test_agent_run_errors.py: given to K05 | test-writer | ➕ added |
| 2026-12-29 21:34 | Integrate (Waves) | runner | ✅ 7 integrated, 0 blocked, not committed |
| 2026-12-29 21:34 | Wave 1: tests/engine/orchestrator/run/agent/exception/test_agent_run_errors.py blocked K05 and no task owned it: given to K05, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-29 21:34 | Wave 1: 1 problem(s) reported by finished tasks sent to their owners: tests/engine/orchestrator/run/agent/exception/test_agent_run_errors.py | workers | 🔁 |
| 2026-12-29 21:34 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-29 21:34 | Wave 1: 7 of 7 tasks done | workers | ✅ |
| 2026-12-29 21:34 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-29 21:34 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-29 21:34 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-29 21:34 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-29 21:34 | Wave 5: 2 of 2 tasks done | workers | ✅ |
| 2026-12-29 21:34 | Verify 1 | verifier | ✅ passed |
| 2026-12-29 21:34 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 4 follow-ups |
| 2026-12-29 21:34 | Integrate (Review) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-29 21:34 | Review fix 1: 4 README(s) the fixes changed pass readmes.py check | runner | ✅ |
| 2026-12-29 21:34 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 2 follow-ups |
| 2026-12-29 21:34 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-29 22:12 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-29 22:12 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.17` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-29 12:07:53 |
| 🕒 Last activity | 2026-12-29 22:12:45 |
| ⏱️ **Overall ticket time** (first start to last activity) | **10h04m52s** |
| 🤖 Time with agents working (sum of runs) | 3h09m29s |
| ⏸️ Time between runs (approvals, fixes) | 6h55m23s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **17.18M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 32k · 40k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 84k | 1.43M | 3.03M | **4.55M** |
| 🔵 sonnet | 0k | 102k | 1.04M | 4.72M | **5.86M** |
| 🟣 opus | 0k | 113k | 320k | 6.33M | **6.77M** |
| **All models** | 0k | 301k | 2.79M | 14.09M | **17.18M** |

### 1. ticket-plan · 2026-12-29 12:07:53 to 12:33:06 · ⏱️ 25m13s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 12:07:53 | 12:14:15 | 6m22s | 3 |
| Check | 12:14:15 | 12:15:14 | 0m59s | 1 |
| Plan | 12:15:15 | 12:28:41 | 13m25s | 1 |
| Write | 12:28:41 | 12:33:06 | 4m25s | 2 |

Tokens of this run: 0k · 110k · 401k · 4.50M · **5.01M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.17 | 🟢 haiku | 12:07:53 | 12:08:59 | 1m06s | 0k | 0k | 31k | 33k | **65k** |
| ✅ claim T9.17 | 🟢 haiku | 12:09:00 | 12:12:01 | 3m00s | 0k | 0k | 31k | 33k | **65k** |
| ✅ ticket-writer T9.17 | 🔵 sonnet | 12:12:02 | 12:14:15 | 2m13s | 0k | 13k | 121k | 785k | **920k** |
| ✅ check TICKET.md T9.17 | 🟢 haiku | 12:14:15 | 12:15:14 | 0m59s | 0k | 0k | 31k | 34k | **66k** |
| ✅ planner T9.17 | 🟣 opus | 12:15:15 | 12:28:41 | 13m25s | 0k | 94k | 121k | 3.54M | **3.75M** |
| ✅ plan.py write T9.17 | 🟢 haiku | 12:28:41 | 12:29:52 | 1m10s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md T9.17 | 🟢 haiku | 12:29:52 | 12:33:06 | 3m13s | 0k | 1k | 33k | 34k | **69k** |

### 2. ticket-run · 2026-12-29 12:37:12 to 12:38:25 · ⏱️ 1m12s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:37:12 | 12:38:25 | 1m12s | 1 |
| Waves | | | not run | 0 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 3k · 35k · 35k · **74k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.17 | 🟢 haiku | 12:37:12 | 12:38:25 | 1m12s | 0k | 3k | 35k | 35k | **74k** |

### 3. ticket-run · 2026-12-29 19:27:14 to 21:37:39 · ⏱️ 2h10m25s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 19:27:14 | 19:28:01 | 0m47s | 2 |
| Waves | 19:28:02 | 20:15:29 | 47m27s | 20 |
| Verify | 20:15:30 | 20:39:19 | 23m48s | 2 |
| Review | 20:39:19 | 21:34:33 | 55m14s | 9 |
| Finish | 21:34:33 | 21:37:39 | 3m05s | 5 |

Tokens of this run: 0k · 176k · 2.09M · 9.37M · **11.64M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.17 | 🟢 haiku | 19:27:14 | 19:27:51 | 0m37s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/1 T9.17 | 🟢 haiku | 19:27:51 | 19:28:01 | 0m09s | 0k | 2k | 33k | 34k | **71k** |
| ✅ K01 test-writer | 🔵 sonnet | 19:28:02 | 19:38:20 | 10m18s | 0k | 1k | 46k | 127k | **176k** |
| ✅ K02 test-writer | 🔵 sonnet | 19:28:03 | 19:31:43 | 3m40s | 0k | 1k | 42k | 130k | **174k** |
| ✅ K03 test-writer | 🔵 sonnet | 19:28:04 | 19:41:18 | 13m14s | 0k | 4k | 50k | 192k | **247k** |
| ✅ K04 test-writer | 🔵 sonnet | 19:28:05 | 19:42:02 | 13m57s | 0k | 5k | 48k | 282k | **336k** |
| ✅ K05 test-writer | 🔵 sonnet | 19:28:06 | 19:42:07 | 14m00s | 0k | 13k | 76k | 431k | **521k** |
| ✅ K06 test-writer | 🔵 sonnet | 19:28:07 | 19:42:02 | 13m55s | 0k | 5k | 51k | 241k | **298k** |
| ✅ K07 test-writer | 🔵 sonnet | 19:28:08 | 19:37:08 | 9m00s | 0k | 2k | 51k | 138k | **192k** |
| ✅ integrate Waves | 🟢 haiku | 19:42:07 | 19:42:20 | 0m12s | 0k | 0k | 32k | 34k | **68k** |
| ✅ blocker claims Wave 1 | 🟢 haiku | 19:42:20 | 19:42:25 | 0m04s | 0k | 0k | 32k | 34k | **68k** |
| ✅ adopt Wave 1 | 🟢 haiku | 19:42:26 | 19:42:34 | 0m07s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 19:42:35 | 19:44:09 | 1m34s | 0k | 2k | 61k | 207k | **271k** |
| ✅ integrate Waves | 🟢 haiku | 19:44:09 | 19:44:15 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K08 implementer | 🔵 sonnet | 19:44:17 | 19:52:03 | 7m45s | 0k | 2k | 59k | 204k | **267k** |
| ✅ K09 implementer | 🔵 sonnet | 19:44:18 | 19:56:09 | 11m51s | 0k | 9k | 65k | 492k | **567k** |
| ✅ integrate Waves | 🟢 haiku | 19:56:09 | 19:56:16 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K10 implementer | 🔵 sonnet | 19:56:18 | 19:58:42 | 2m23s | 0k | 2k | 46k | 265k | **314k** |
| ✅ integrate Waves | 🟢 haiku | 19:58:44 | 19:58:50 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K11 implementer | 🔵 sonnet | 19:58:51 | 20:13:11 | 14m20s | 0k | 6k | 115k | 201k | **324k** |
| ✅ integrate Waves | 🟢 haiku | 20:13:11 | 20:13:17 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K12 doc-writer | 🟢 haiku | 20:13:18 | 20:15:23 | 2m04s | 0k | 26k | 103k | 1.01M | **1.14M** |
| ✅ K13 doc-writer | 🟢 haiku | 20:13:19 | 20:13:43 | 0m24s | 0k | 4k | 42k | 166k | **213k** |
| ✅ integrate Waves | 🟢 haiku | 20:15:23 | 20:15:29 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 20:15:30 | 20:39:08 | 23m37s | 0k | 0k | 66k | 4k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 20:39:09 | 20:39:19 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 20:39:19 | 20:42:17 | 2m58s | 0k | 13k | 142k | 2.39M | **2.55M** |
| ✅ K12 doc-writer (fix) | 🟢 haiku | 20:42:18 | 20:42:57 | 0m39s | 0k | 7k | 52k | 435k | **494k** |
| ✅ K13 doc-writer (fix) | 🟢 haiku | 20:42:19 | 20:42:43 | 0m23s | 0k | 4k | 42k | 215k | **263k** |
| ✅ integrate Review | 🟢 haiku | 20:42:57 | 20:43:03 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ READMEs of review fix 1 | 🟢 haiku | 20:43:03 | 20:43:12 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ readmes.py check after review fix 1 | 🟢 haiku | 20:43:13 | 20:43:22 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 20:43:23 | 21:33:23 | 50m00s | 0k | 0k | 66k | 9k | **76k** |
| ✅ verdict page 0 | 🟢 haiku | 21:33:24 | 21:33:33 | 0m09s | 0k | 2k | 33k | 34k | **70k** |
| ✅ reviewer round 2 | 🟣 opus | 21:33:33 | 21:34:33 | 1m00s | 0k | 5k | 56k | 403k | **465k** |
| ✅ events T9.17 | 🟢 haiku | 21:34:33 | 21:34:41 | 0m07s | 0k | 2k | 34k | 35k | **71k** |
| ✅ scribe T9.17 | 🟢 haiku | 21:34:42 | 21:35:00 | 0m18s | 0k | 4k | 40k | 169k | **213k** |
| ✅ explainer T9.17 | 🔵 sonnet | 21:34:42 | 21:37:31 | 2m49s | 0k | 29k | 169k | 1.01M | **1.21M** |
| ✅ docs check T9.17 1 | 🟢 haiku | 21:37:31 | 21:37:35 | 0m03s | 0k | 0k | 31k | 34k | **66k** |
| ✅ timings T9.17 | 🟢 haiku | 21:37:35 | 21:37:39 | 0m03s | 0k | 0k | 31k | 34k | **66k** |

### 4. ticket-run · 2026-12-29 21:40:07 to 22:12:45 · ⏱️ 32m38s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 21:40:07 | 21:40:44 | 0m37s | 2 |
| Waves | | | not run | 0 |
| Verify | 21:40:44 | 22:12:31 | 31m47s | 2 |
| Review | | | not run | 0 |
| Finish | 22:12:32 | 22:12:45 | 0m13s | 3 |

Tokens of this run: 0k · 10k · 257k · 188k · **456k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.17 | 🟢 haiku | 21:40:07 | 21:40:35 | 0m28s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/1 T9.17 | 🟢 haiku | 21:40:35 | 21:40:44 | 0m08s | 0k | 2k | 33k | 34k | **70k** |
| ✅ verifier round 1 | 🟢 haiku | 21:40:44 | 22:12:22 | 31m37s | 0k | 0k | 62k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 22:12:22 | 22:12:31 | 0m09s | 0k | 2k | 33k | 34k | **70k** |
| ✅ events T9.17 | 🟢 haiku | 22:12:32 | 22:12:37 | 0m05s | 0k | 0k | 32k | 34k | **66k** |
| ✅ docs check T9.17 1 | 🟢 haiku | 22:12:39 | 22:12:42 | 0m03s | 0k | 0k | 31k | 34k | **66k** |
| 🔄 integrator finish T9.17 | 🔵 sonnet | 22:12:43 | 22:12:45 | 0m02s | 0k | 0k | 28k | 6k | **35k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/conf/README.md` | The `agent-kinds` row (line ~130) went in after the `head-to-head` paragraph, among table rows that already sat outside the table before this ticket (`untrusted-briefs`, `qa-runner`), so it does not render as a table row. Move these rows back into the sections table above the paragraph. |
| `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/codex/README.md` | Replace "the kinds added by T9.17" with a description of those kinds (the role kinds of REQ-T06-21), so the README does not date. |
| `tests/module/rule/efficiency/writing/test_writing.py` | No test checks that EfficiencyReportWriting builds its request with `efficiency-analyst`. Integration and TicketAgent have tests for this, and the code is unchanged. Add an assertion on the recorded request's agent_kind (and now its read-only tools) in the stand-in analyst test. |
| `tests/engine/orchestrator/run/agent/exception/test_agent_run_errors.py` | The export test now checks only a subset and the sort order, so an unexpected export goes unnoticed. Consider one test that checks the package's `__all__` exactly against the union of both families. |
| `src/hscaffold/engine/orchestrator/README.md` | Lines 234-235 end the read-only list with the fragment "The four of [D59](...)).": it is not a sentence and has a stray `)`. Finish it the way `conf/README.md:163-164` does ("The four names of D59 are among them, and the ticket writer and the efficiency analyst are read-only too"), or drop it and keep the D59 link on the read-only sentence. The list of ten kinds is correct. |
| `src/hscaffold/conf/README.md` | Line 163 says "The four names of D59" without naming them, and D59 has no list of four read-only kinds that a reader can find. Name the four kinds, or link the passage of D59 meant. |
