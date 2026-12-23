# 🎫 T5.20: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-16](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)
- [📌 REQ-T05-10 One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)
- [📌 REQ-T01-02 `harness.yaml` validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📏 BR-F5-12 No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [Configuration](../../technical/configuration.md#orchestrator)
- [Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
|------|-------|----|--------|
| 2026-12-23 16:28 | Plan written: 15 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-23 18:38 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-23 18:38 | Wave 1: 5 of 5 tasks done | workers | ✅ |
| 2026-12-23 18:38 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-23 18:38 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-23 18:38 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-23 18:38 | Wave 3: 4 of 4 tasks done | workers | ✅ |
| 2026-12-23 18:38 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-23 18:38 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-23 18:38 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 18:38 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 18:38 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-23 18:38 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-23 18:38 | Verify 2 | verifier | ✅ passed |
| 2026-12-23 18:38 | Review 1 (full) | reviewer | ✅ 0 blocking, 9 follow-ups |
| 2026-12-23 18:38 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-23 19:07 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-23 19:07 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/module/ticket/plan/planning.py src/hscaffold/module/ticket/opening/opening.py src/hscaffold/module/rule/efficiency/writing/writing.py tests/module/ticket/plan tests/module/ticket/opening | The planner of /ticket-plan (planning.py:201), the ticket writer (opening.py:265) and the efficiency analyst (writing.py:90) still start on the first tool of ai-tools. `orchestrator.routing: {planner: codex}` loads without error and is then ignored. Route these through AgentRouting.adapter_for(kind) when no adapter is given, with a test for each. This is outside the approved plan (TKT-11), so it needs a ticket or a plan change the person approves. The ticket's criteria cover only the ticket run and the pack run, so this does not hold the merge. |
| src/hscaffold/engine/orchestrator/README.md | The routing section says routing lets a project 'spend a planner on one provider', and the requirements table says every agent kind runs on its routed tool. In fact only the agents of a ticket run (workers, integrator, reviewer, fixers) and a pack run wrapped in RoutedStepPerformer are routed. Say so until the planner and the ticket writer are routed. Also, step 3 says 'The caller passes that provider to the credit check', but nothing in src/ calls provider_for or CreditCheck yet. Say that provider_for is what the credit check's caller will use. |
| src/hscaffold/module/ticket/README.md | The status note says routing was built 'by T6.16'. It should say T5.20. 'When TicketRun is given none, it builds one from the configuration' should add 'and no adapter either'. |
| src/hscaffold/core/config/README.md src/hscaffold/engine/orchestrator/README.md | The examples use 'claude' (and 'other-tool') as ai-tools ids. HarnessConfig accepts only AiToolId values, so a harness.yaml with `ai-tools: [claude, codex]` is refused. Use 'claude-code'. |
| src/hscaffold/module/ticket/run/run.py | With no orchestrator.routing and no adapter, initialize now checks the first tool twice: once in the gate and again in routing.check_available. That starts one extra `--version` process per run. Skip the routing check for tools the gate already checked, or skip it when is_routed() is False. |
| tests/engine/orchestrator/routing/tool/first.py tests/engine/orchestrator/routing/tool/second.py tests/engine/orchestrator/routing/pack/stand_in_first.py tests/engine/orchestrator/routing/pack/stand_in_second.py tests/module/ticket/run/tool/first.py tests/module/ticket/run/tool/second.py | There are three pairs of first and second stand-in tools. Merge them into one shared pair, for example under tests/engine/orchestrator/routing/tool/, and reuse it. |
| tests/module/ticket/run/run/test_routing.py | The run test checks the tier of each request. Also check its reasoning level (request.reasoning), so the 'level' part of criterion 1 is tested end to end. |
| src/hscaffold/model/core/config/orchestrator/config.py | The Notes of validate_routing still say the check against ai-tools 'belong[s] to T5.20'. Point them to HarnessConfigFile._check_routing. This file is held by T6.02, so make the change after it merges. |
| src/hscaffold/engine/orchestrator/routing/routing.py | provider_for reads the class attribute CATALOG_PROVIDER. OpenAgentAdapter (T5.26, not committed yet) keeps its provider on the instance (`self.provider`). Read the instance's provider when there is one, so an open multi-provider agent is metered under its real provider. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T5.20` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-23 16:17:38 |
| 🕒 Last activity | 2026-12-23 19:08:06 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h50m27s** |
| 🤖 Time with agents working (sum of runs) | 2h40m14s |
| ⏸️ Time between runs (approvals, fixes) | 10m12s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **18.48M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 44k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 75k | 1.39M | 3.34M | **4.81M** |
| 🔵 sonnet | 0k | 151k | 1.36M | 6.91M | **8.42M** |
| 🟣 opus | 0k | 89k | 294k | 4.87M | **5.25M** |
| **All models** | 0k | 315k | 3.05M | 15.12M | **18.48M** |

### 1. ticket-plan · 2026-12-23 16:17:38 to 16:28:46 · ⏱️ 11m08s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 16:17:38 | 16:18:55 | 1m16s | 3 |
| Check | 16:18:55 | 16:19:35 | 0m40s | 3 |
| Plan | 16:19:36 | 16:28:25 | 8m48s | 1 |
| Write | 16:28:25 | 16:28:46 | 0m21s | 2 |

Tokens of this run: 0k · 81k · 528k · 2.65M · **3.26M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T5.20 | 🟢 haiku | 16:17:38 | 16:17:45 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ claim T5.20 | 🟢 haiku | 16:17:46 | 16:17:51 | 0m05s | 0k | 0k | 31k | 34k | **66k** |
| ✅ ticket-writer T5.20 | 🔵 sonnet | 16:17:52 | 16:18:55 | 1m02s | 0k | 11k | 122k | 505k | **638k** |
| ✅ check TICKET.md T5.20 | 🟢 haiku | 16:18:55 | 16:19:07 | 0m12s | 0k | 0k | 32k | 34k | **67k** |
| ✅ ticket-writer fix T5.20 | 🔵 sonnet | 16:19:07 | 16:19:24 | 0m16s | 0k | 2k | 43k | 177k | **223k** |
| ✅ check TICKET.md T5.20 | 🟢 haiku | 16:19:24 | 16:19:35 | 0m11s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T5.20 | 🟣 opus | 16:19:36 | 16:28:25 | 8m48s | 0k | 64k | 168k | 1.76M | **1.99M** |
| ✅ plan.py write T5.20 | 🟢 haiku | 16:28:25 | 16:28:29 | 0m03s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md T5.20 | 🟢 haiku | 16:28:29 | 16:28:46 | 0m17s | 0k | 1k | 33k | 35k | **69k** |

### 2. ticket-run · 2026-12-23 16:34:10 to 18:40:52 · ⏱️ 2h06m41s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 16:34:10 | 16:34:46 | 0m36s | 4 |
| Waves | 16:34:47 | 17:30:34 | 55m46s | 21 |
| Verify | 17:30:35 | 18:31:39 | 1h01m04s | 7 |
| Review | 18:31:40 | 18:38:03 | 6m22s | 1 |
| Finish | 18:38:03 | 18:40:52 | 2m48s | 5 |

Tokens of this run: 0k · 223k · 2.18M · 12.21M · **14.61M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.20 | 🟢 haiku | 16:34:10 | 16:34:41 | 0m30s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/3 T5.20 | 🟢 haiku | 16:34:41 | 16:34:46 | 0m05s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 2/3 T5.20 | 🟢 haiku | 16:34:41 | 16:34:46 | 0m05s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 3/3 T5.20 | 🟢 haiku | 16:34:41 | 16:34:46 | 0m05s | 0k | 1k | 32k | 34k | **67k** |
| ✅ K01 test-writer | 🔵 sonnet | 16:34:47 | 16:41:28 | 6m40s | 0k | 19k | 108k | 752k | **881k** |
| ✅ K02 test-writer | 🔵 sonnet | 16:34:48 | 16:41:28 | 6m39s | 0k | 15k | 102k | 933k | **1.05M** |
| ✅ K03 test-writer | 🔵 sonnet | 16:34:49 | 16:41:28 | 6m39s | 0k | 5k | 65k | 311k | **381k** |
| ✅ K04 test-writer | 🔵 sonnet | 16:34:49 | 16:41:28 | 6m38s | 0k | 7k | 66k | 256k | **330k** |
| ✅ K05 test-writer | 🔵 sonnet | 16:34:50 | 16:41:28 | 6m37s | 0k | 22k | 139k | 1.47M | **1.63M** |
| ✅ integrate Waves | 🟢 haiku | 16:41:28 | 16:41:28 | 0m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ integrate Waves | 🟢 haiku | 16:44:13 | 16:47:14 | 3m00s | 0k | 0k | 30k | 34k | **66k** |
| ✅ K06 implementer | 🔵 sonnet | 16:47:16 | 16:57:03 | 9m47s | 0k | 8k | 63k | 298k | **370k** |
| ✅ K08 implementer | 🔵 sonnet | 16:47:17 | 16:54:50 | 7m33s | 0k | 4k | 53k | 230k | **288k** |
| ✅ K09 implementer | 🔵 sonnet | 16:47:18 | 16:52:36 | 5m18s | 0k | 2k | 41k | 128k | **172k** |
| ✅ integrate Waves | 🟢 haiku | 16:57:03 | 16:57:15 | 0m12s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K07 implementer | 🔵 sonnet | 16:57:16 | 17:15:39 | 18m22s | 0k | 3k | 105k | 193k | **302k** |
| ✅ K10 implementer | 🔵 sonnet | 16:57:17 | 17:15:59 | 18m41s | 0k | 3k | 97k | 202k | **304k** |
| ✅ K13 doc-writer | 🟢 haiku | 16:57:18 | 16:58:55 | 1m37s | 0k | 4k | 44k | 357k | **406k** |
| ✅ K14 doc-writer | 🟢 haiku | 16:57:19 | 16:59:05 | 1m45s | 0k | 4k | 46k | 274k | **326k** |
| ✅ integrate Waves | 🟢 haiku | 17:15:59 | 17:16:10 | 0m10s | 0k | 0k | 31k | 34k | **67k** |
| ✅ K11 implementer | 🔵 sonnet | 17:16:11 | 17:29:29 | 13m18s | 0k | 10k | 85k | 519k | **615k** |
| ✅ K12 doc-writer | 🟢 haiku | 17:16:11 | 17:17:21 | 1m09s | 0k | 14k | 76k | 774k | **865k** |
| ✅ integrate Waves | 🟢 haiku | 17:29:29 | 17:29:36 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K15 doc-writer | 🟢 haiku | 17:29:38 | 17:30:28 | 0m50s | 0k | 9k | 54k | 690k | **754k** |
| ✅ integrate Waves | 🟢 haiku | 17:30:29 | 17:30:34 | 0m05s | 0k | 0k | 31k | 34k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 17:30:35 | 18:01:20 | 30m45s | 0k | 1k | 65k | 43k | **110k** |
| ✅ verdict page 0 | 🟢 haiku | 18:01:20 | 18:01:34 | 0m14s | 0k | 4k | 34k | 34k | **73k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 18:01:35 | 18:13:01 | 11m25s | 0k | 2k | 43k | 171k | **217k** |
| ✅ FIX-tests/core/exception/test_catalog.py test-writer (fix) | 🔵 sonnet | 18:01:36 | 18:12:18 | 10m41s | 0k | 3k | 46k | 212k | **262k** |
| ✅ integrate Verify | 🟢 haiku | 18:13:01 | 18:13:10 | 0m08s | 0k | 0k | 30k | 34k | **66k** |
| ✅ verifier round 2 | 🟢 haiku | 18:13:10 | 18:30:17 | 17m07s | 0k | 0k | 71k | 33k | **105k** |
| ✅ verdict page 0 | 🟢 haiku | 18:30:20 | 18:31:39 | 1m19s | 0k | 3k | 33k | 35k | **72k** |
| ✅ reviewer round 1 | 🟣 opus | 18:31:40 | 18:38:03 | 6m22s | 0k | 24k | 125k | 3.11M | **3.26M** |
| ✅ events T5.20 | 🟢 haiku | 18:38:03 | 18:38:10 | 0m06s | 0k | 1k | 32k | 35k | **69k** |
| ✅ scribe T5.20 | 🟢 haiku | 18:38:10 | 18:40:33 | 2m22s | 0k | 6k | 50k | 173k | **231k** |
| ✅ explainer T5.20 | 🔵 sonnet | 18:38:10 | 18:40:44 | 2m34s | 0k | 27k | 137k | 547k | **712k** |
| ✅ docs check T5.20 1 | 🟢 haiku | 18:40:44 | 18:40:47 | 0m03s | 0k | 0k | 31k | 35k | **67k** |
| ✅ timings T5.20 | 🟢 haiku | 18:40:48 | 18:40:52 | 0m03s | 0k | 0k | 31k | 35k | **67k** |

### 3. ticket-run · 2026-12-23 18:45:41 to 19:08:06 · ⏱️ 22m25s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 18:45:41 | 18:46:18 | 0m37s | 4 |
| Waves | | | not run | 0 |
| Verify | 18:46:18 | 19:07:52 | 21m33s | 2 |
| Review | | | not run | 0 |
| Finish | 19:07:52 | 19:08:06 | 0m14s | 3 |

Tokens of this run: 0k · 10k · 338k · 266k · **615k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.20 | 🟢 haiku | 18:45:41 | 18:46:06 | 0m25s | 0k | 3k | 36k | 37k | **78k** |
| ✅ outline 1/3 T5.20 | 🟢 haiku | 18:46:07 | 18:46:12 | 0m05s | 0k | 1k | 33k | 36k | **71k** |
| ✅ outline 2/3 T5.20 | 🟢 haiku | 18:46:07 | 18:46:18 | 0m11s | 0k | 1k | 33k | 36k | **71k** |
| ✅ outline 3/3 T5.20 | 🟢 haiku | 18:46:07 | 18:46:18 | 0m11s | 0k | 1k | 33k | 36k | **71k** |
| ✅ verifier round 1 | 🟢 haiku | 18:46:18 | 19:07:44 | 21m25s | 0k | 0k | 65k | 9k | **75k** |
| ✅ verdict page 0 | 🟢 haiku | 19:07:45 | 19:07:52 | 0m06s | 0k | 1k | 34k | 36k | **72k** |
| ✅ events T5.20 | 🟢 haiku | 19:07:52 | 19:07:59 | 0m06s | 0k | 0k | 32k | 36k | **69k** |
| ✅ docs check T5.20 1 | 🟢 haiku | 19:08:00 | 19:08:03 | 0m03s | 0k | 0k | 32k | 36k | **68k** |
| 🔄 integrator finish T5.20 | 🔵 sonnet | 19:08:04 | 19:08:06 | 0m02s | 0k | 0k | 36k | 0k | **36k** |
<!-- /timings -->
