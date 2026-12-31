# 🎫 T9.20: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [AI coding tool interface](../../technical/interfaces/ai-tool.md#operations)
- [📌 REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)
- [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T06-09: One credit check shared by every session](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)
- [🔌 I-T05-01: AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [AI coding tool interface](../../technical/interfaces/ai-tool.md#lacks)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-31 00:52 | Plan written: 14 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-31 00:57 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-31 02:15 | No task owned tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py: given to K09 | implementer | ➕ added |
| 2026-12-31 02:15 | No task owned tests/extension/adapter/ai/gemini/test_scopes.py: given to K09 | implementer | ➕ added |
| 2026-12-31 02:15 | No task owned tests/extension/adapter/ai/cursor/test_headless.py: given to K10 | implementer | ➕ added |
| 2026-12-31 03:23 | Integrate (Waves) | integrator | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-31 03:23 | Wave 1: 6 of 6 tasks done | workers | ✅ |
| 2026-12-31 03:23 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-31 03:23 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-31 03:23 | Wave 3: tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py blocks K09, and uv run pytest "tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py" -q -n 2 passes in its home but fails with the change of K09 in its worktree: claim confirmed (TKT-19) | workflow | 🔎 |
| 2026-12-31 03:23 | Wave 3: tests/extension/adapter/ai/gemini/test_scopes.py blocks K09, and uv run pytest "tests/extension/adapter/ai/gemini/test_scopes.py" -q -n 2 passes in its home but fails with the change of K09 in its worktree: claim confirmed (TKT-19) | workflow | 🔎 |
| 2026-12-31 03:23 | Wave 3: tests/extension/adapter/ai/cursor/test_headless.py blocks K10, and uv run pytest "tests/extension/adapter/ai/cursor/test_headless.py" -q -n 2 passes in its home but fails with the change of K10 in its worktree: claim confirmed (TKT-19) | workflow | 🔎 |
| 2026-12-31 03:23 | Wave 3: tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py blocked K09 and no task owned it: given to K09, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-31 03:23 | Wave 3: tests/extension/adapter/ai/gemini/test_scopes.py blocked K09 and no task owned it: given to K09, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-31 03:23 | Wave 3: tests/extension/adapter/ai/cursor/test_headless.py blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-31 03:23 | Wave 3: 3 of 3 tasks done | workers | ✅ |
| 2026-12-31 03:23 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-31 03:23 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-31 03:23 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-31 03:23 | Verify: docs/technical/guides/adapter.md is no test, never given to the test-writer K03: plan change needed (TKT-4, TKT-11) | workflow | ⛔ |
| 2026-12-31 03:23 | Stopped: a fixer blocked, or a hand-off refused as a whole, by a file no task of the approved plan owns, or by a file whose adoption left PLAN.md failing check_plan.py, plan change needed (TKT-19). Open: pytest tests/contract/ai/contract.py: FAILED tests/contract/ai/test_contract.py::TestAiAdapterContract::test_no_capability_is_silently_missing[SampleToolAdapter] - AssertionError: Adapter 'sample': these capabilities are neither implemented nor reported as lacking: ['rate-limit-answer'].; pytest tests/contract/ai/test_contract.py: FAILED tests/contract/ai/test_contract.py::TestAiAdapterContract::test_no_capability_is_silently_missing[SampleToolAdapter] - AssertionError: Adapter 'sample': these capabilities are neither implemented nor reported as lacking: ['rate-limit-answer']. | workflow | ❌ |
| 2026-12-31 03:23 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T9.20 continues it | workflow | ⚠️ |
| 2026-12-31 03:24 | Plan change: K15 doc-writer owns docs/technical/guides/adapter.md (the sample adapter lists the rate-limit-answer lack), approved under the standing plan-change approval | 👤 person | 🟢 |
| 2026-12-31 05:31 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-31 05:31 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-31 05:31 | Verify 1 | verifier | ✅ passed |
| 2026-12-31 05:31 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 3 follow-ups |
| 2026-12-31 05:31 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-31 05:31 | Review fix 1: 1 README(s) the fixes changed pass readmes.py check | runner | ✅ |
| 2026-12-31 05:31 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 0 follow-ups |
| 2026-12-31 05:31 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-31 06:05 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-31 06:05 | Verify 1 (1 not applicable) | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.20` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-31 00:38:57 |
| 🕒 Last activity | 2026-12-31 06:06:02 |
| ⏱️ **Overall ticket time** (first start to last activity) | **5h27m04s** |
| 🤖 Time with agents working (sum of runs) | 4h56m06s |
| ⏸️ Time between runs (approvals, fixes) | 30m57s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **17.61M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 36k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 99k | 1.73M | 3.34M | **5.17M** |
| 🔵 sonnet | 0k | 111k | 1.37M | 6.91M | **8.38M** |
| 🟣 opus | 0k | 101k | 318k | 3.63M | **4.05M** |
| **All models** | 0k | 312k | 3.42M | 13.88M | **17.61M** |

### 1. ticket-plan · 2026-12-31 00:38:57 to 00:53:03 · ⏱️ 14m05s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 00:38:57 | 00:40:54 | 1m56s | 3 |
| Check | 00:40:54 | 00:41:06 | 0m11s | 1 |
| Plan | 00:41:06 | 00:52:43 | 11m37s | 1 |
| Write | 00:52:44 | 00:53:03 | 0m19s | 2 |

Tokens of this run: 0k · 98k · 470k · 3.03M · **3.60M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.20 | 🟢 haiku | 00:38:57 | 00:39:03 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ claim T9.20 | 🟢 haiku | 00:39:04 | 00:39:11 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ ticket-writer T9.20 | 🔵 sonnet | 00:39:17 | 00:40:54 | 1m37s | 0k | 9k | 146k | 594k | **750k** |
| ✅ check TICKET.md T9.20 | 🟢 haiku | 00:40:54 | 00:41:06 | 0m11s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T9.20 | 🟣 opus | 00:41:06 | 00:52:43 | 11m37s | 0k | 86k | 162k | 2.27M | **2.52M** |
| ✅ plan.py write T9.20 | 🟢 haiku | 00:52:44 | 00:52:47 | 0m03s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md T9.20 | 🟢 haiku | 00:52:48 | 00:53:03 | 0m14s | 0k | 1k | 33k | 34k | **69k** |

### 2. ticket-run · 2026-12-31 01:20:04 to 03:23:31 · ⏱️ 2h03m26s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 01:20:04 | 01:20:51 | 0m46s | 2 |
| Waves | 01:20:52 | 02:35:44 | 1h14m51s | 21 |
| Verify | 02:35:45 | 03:23:17 | 47m31s | 5 |
| Review | | | not run | 0 |
| Finish | 03:23:18 | 03:23:31 | 0m13s | 1 |

Tokens of this run: 0k · 144k · 1.72M · 7.57M · **9.44M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.20 | 🟢 haiku | 01:20:04 | 01:20:40 | 0m35s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/1 T9.20 | 🟢 haiku | 01:20:40 | 01:20:51 | 0m10s | 0k | 2k | 34k | 34k | **71k** |
| ✅ K01 test-writer | 🔵 sonnet | 01:20:52 | 01:26:43 | 5m51s | 0k | 4k | 53k | 246k | **304k** |
| ✅ K02 test-writer | 🔵 sonnet | 01:20:53 | 01:21:44 | 0m50s | 0k | 1k | 41k | 128k | **171k** |
| ✅ K03 test-writer | 🔵 sonnet | 01:20:54 | 01:33:00 | 12m05s | 0k | 15k | 177k | 813k | **1.01M** |
| ✅ K04 test-writer | 🔵 sonnet | 01:20:56 | 01:28:16 | 7m20s | 0k | 7k | 73k | 270k | **351k** |
| ✅ K05 test-writer | 🔵 sonnet | 01:20:57 | 01:28:18 | 7m21s | 0k | 8k | 86k | 877k | **972k** |
| ✅ K06 test-writer | 🔵 sonnet | 01:20:58 | 01:28:58 | 7m59s | 0k | 5k | 61k | 372k | **439k** |
| ✅ integrate Waves | 🟢 haiku | 01:33:10 | 01:34:22 | 1m11s | 0k | 0k | 32k | 34k | **68k** |
| ✅ integrator Waves | 🔵 sonnet | 01:34:23 | 01:36:21 | 1m58s | 0k | 8k | 87k | 773k | **869k** |
| ✅ K07 implementer | 🔵 sonnet | 01:36:22 | 01:45:14 | 8m51s | 0k | 1k | 40k | 84k | **126k** |
| ✅ K08 implementer | 🔵 sonnet | 01:36:23 | 01:51:43 | 15m19s | 0k | 4k | 47k | 182k | **234k** |
| ✅ K14 doc-writer | 🟢 haiku | 01:36:24 | 01:36:53 | 0m28s | 0k | 3k | 52k | 312k | **369k** |
| ✅ integrate Waves | 🟢 haiku | 01:51:44 | 01:53:10 | 1m25s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K09 implementer | 🔵 sonnet | 01:53:12 | 02:14:31 | 21m18s | 0k | 6k | 70k | 516k | **593k** |
| ❌ K10 implementer | 🔵 sonnet | 01:53:14 | 02:09:16 | 16m02s | 0k | 3k | 56k | 293k | **353k** |
| ✅ K11 implementer | 🔵 sonnet | 01:53:15 | 02:11:33 | 18m18s | 0k | 1k | 47k | 138k | **188k** |
| ✅ blocker claims Wave 3 | 🟢 haiku | 02:14:31 | 02:14:58 | 0m27s | 0k | 5k | 38k | 36k | **80k** |
| ✅ adopt Wave 3 | 🟢 haiku | 02:14:59 | 02:15:15 | 0m15s | 0k | 1k | 33k | 34k | **69k** |
| ✅ K09 implementer | 🔵 sonnet | 02:15:16 | 02:34:05 | 18m48s | 0k | 5k | 68k | 269k | **343k** |
| ✅ K10 implementer | 🔵 sonnet | 02:15:17 | 02:29:42 | 14m24s | 0k | 5k | 55k | 293k | **354k** |
| ✅ integrate Waves | 🟢 haiku | 02:34:05 | 02:34:21 | 0m16s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K12 doc-writer | 🟢 haiku | 02:34:23 | 02:35:14 | 0m51s | 0k | 7k | 67k | 520k | **596k** |
| ✅ K13 doc-writer | 🟢 haiku | 02:34:24 | 02:35:35 | 1m11s | 0k | 14k | 76k | 693k | **783k** |
| ✅ integrate Waves | 🟢 haiku | 02:35:36 | 02:35:44 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 02:35:45 | 03:19:24 | 43m39s | 0k | 1k | 69k | 43k | **114k** |
| ✅ verdict page 0 | 🟢 haiku | 03:19:25 | 03:19:39 | 0m14s | 0k | 4k | 35k | 34k | **74k** |
| ❌ K03 test-writer (fix) | 🔵 sonnet | 03:19:40 | 03:22:46 | 3m05s | 0k | 5k | 72k | 318k | **396k** |
| ✅ blocker claims Verify | 🟢 haiku | 03:22:46 | 03:23:12 | 0m25s | 0k | 6k | 38k | 35k | **80k** |
| ✅ adopt Verify | 🟢 haiku | 03:23:12 | 03:23:17 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ events T9.20 | 🟢 haiku | 03:23:18 | 03:23:31 | 0m13s | 0k | 3k | 37k | 36k | **77k** |

### 3. ticket-run · 2026-12-31 03:25:18 to 05:32:52 · ⏱️ 2h07m34s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 03:25:18 | 03:25:58 | 0m40s | 2 |
| Waves | 03:25:59 | 03:26:32 | 0m32s | 2 |
| Verify | 03:26:33 | 04:35:20 | 1h08m47s | 2 |
| Review | 04:35:20 | 05:30:58 | 55m38s | 8 |
| Finish | 05:30:59 | 05:32:52 | 1m53s | 5 |

Tokens of this run: 0k · 58k · 947k · 3.10M · **4.10M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.20 | 🟢 haiku | 03:25:18 | 03:25:46 | 0m28s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/1 T9.20 | 🟢 haiku | 03:25:47 | 03:25:58 | 0m11s | 0k | 3k | 34k | 34k | **72k** |
| ✅ K15 doc-writer | 🟢 haiku | 03:25:59 | 03:26:24 | 0m25s | 0k | 2k | 37k | 203k | **243k** |
| ✅ integrate Waves | 🟢 haiku | 03:26:25 | 03:26:32 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 03:26:33 | 04:35:09 | 1h08m36s | 0k | 0k | 72k | 43k | **116k** |
| ✅ verdict page 0 | 🟢 haiku | 04:35:10 | 04:35:20 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 04:35:20 | 04:37:23 | 2m03s | 0k | 11k | 100k | 1.09M | **1.21M** |
| ✅ K12 doc-writer (fix) | 🟢 haiku | 04:37:24 | 04:37:56 | 0m31s | 0k | 4k | 48k | 171k | **223k** |
| ✅ integrate Review | 🟢 haiku | 04:37:57 | 04:38:04 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ READMEs of review fix 1 | 🟢 haiku | 04:38:05 | 04:38:14 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ readmes.py check after review fix 1 | 🟢 haiku | 04:38:15 | 04:38:18 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 04:38:19 | 05:30:06 | 51m47s | 0k | 0k | 73k | 38k | **112k** |
| ✅ verdict page 0 | 🟢 haiku | 05:30:07 | 05:30:17 | 0m10s | 0k | 2k | 37k | 31k | **71k** |
| ✅ reviewer round 2 | 🟣 opus | 05:30:17 | 05:30:58 | 0m41s | 0k | 3k | 54k | 272k | **330k** |
| ✅ events T9.20 | 🟢 haiku | 05:30:59 | 05:31:04 | 0m05s | 0k | 1k | 33k | 35k | **69k** |
| ✅ scribe T9.20 | 🟢 haiku | 05:31:05 | 05:31:24 | 0m19s | 0k | 3k | 43k | 159k | **207k** |
| ✅ explainer T9.20 | 🔵 sonnet | 05:31:05 | 05:32:43 | 1m37s | 0k | 14k | 143k | 732k | **890k** |
| ✅ docs check T9.20 1 | 🟢 haiku | 05:32:43 | 05:32:47 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T9.20 | 🟢 haiku | 05:32:48 | 05:32:52 | 0m04s | 0k | 0k | 32k | 34k | **67k** |

### 4. ticket-run · 2026-12-31 05:35:02 to 06:06:02 · ⏱️ 30m59s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 05:35:02 | 05:35:42 | 0m39s | 2 |
| Waves | | | not run | 0 |
| Verify | 05:35:42 | 06:05:37 | 29m54s | 2 |
| Review | | | not run | 0 |
| Finish | 06:05:37 | 06:06:02 | 0m24s | 3 |

Tokens of this run: 0k · 10k · 274k · 177k · **462k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.20 | 🟢 haiku | 05:35:02 | 05:35:31 | 0m28s | 0k | 3k | 36k | 35k | **76k** |
| ✅ outline 1/1 T9.20 | 🟢 haiku | 05:35:31 | 05:35:42 | 0m10s | 0k | 3k | 34k | 34k | **72k** |
| ✅ verifier round 1 | 🟢 haiku | 05:35:42 | 06:05:26 | 29m43s | 0k | 0k | 65k | 4k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 06:05:27 | 06:05:37 | 0m10s | 0k | 2k | 37k | 31k | **71k** |
| ✅ events T9.20 | 🟢 haiku | 06:05:37 | 06:05:51 | 0m13s | 0k | 0k | 32k | 34k | **68k** |
| ✅ docs check T9.20 1 | 🟢 haiku | 06:05:55 | 06:05:58 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| 🔄 integrator finish T9.20 | 🔵 sonnet | 06:05:59 | 06:06:02 | 0m02s | 0k | 0k | 35k | 0k | **35k** |
<!-- /timings -->
