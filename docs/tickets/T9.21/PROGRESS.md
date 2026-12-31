# 🎫 T9.21: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)
- [📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)
- [📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)
- [📏 BR-F2-06: The inference agent only reads the code](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md)
- [📏 BR-F5-10: Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
|---|---|---|---|
| 2026-12-31 00:53 | Plan written: 18 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-31 04:06 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-31 04:06 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-31 04:06 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-31 04:06 | Wave 2: 5 of 5 tasks done | workers | ✅ |
| 2026-12-31 04:06 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-31 04:06 | Wave 3: 3 of 3 tasks done | workers | ✅ |
| 2026-12-31 04:06 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-31 04:06 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-31 04:06 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-31 04:06 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-31 04:06 | Verify: 1 blocking file(s) sent to their owners: tests/module/adoption/screen/spec/agent/test_agent.py | workers | 🔁 |
| 2026-12-31 04:06 | Verify 2 | verifier | ✅ passed |
| 2026-12-31 04:06 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 10 follow-ups |
| 2026-12-31 04:06 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-31 04:06 | Review fix 1: 1 README(s) the fixes changed pass readmes.py check | runner | ✅ |
| 2026-12-31 04:06 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2026-12-31 04:06 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-31 04:50 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-31 04:50 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.21` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-31 00:38:57 |
| 🕒 Last activity | 2026-12-31 04:50:59 |
| ⏱️ **Overall ticket time** (first start to last activity) | **4h12m01s** |
| 🤖 Time with agents working (sum of runs) | 3h59m56s |
| ⏸️ Time between runs (approvals, fixes) | 12m05s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **29.50M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 33k · 44k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 77k | 1.45M | 4.36M | **5.89M** |
| 🔵 sonnet | 0k | 211k | 1.83M | 12.22M | **14.26M** |
| 🟣 opus | 0k | 120k | 411k | 8.81M | **9.35M** |
| **All models** | 0k | 408k | 3.70M | 25.39M | **29.50M** |

### 1. ticket-plan · 2026-12-31 00:38:57 to 00:53:57 · ⏱️ 14m59s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 00:38:57 | 00:41:14 | 2m16s | 3 |
| Check | 00:41:14 | 00:41:20 | 0m06s | 1 |
| Plan | 00:41:21 | 00:53:36 | 12m15s | 1 |
| Write | 00:53:37 | 00:53:57 | 0m20s | 2 |

Tokens of this run: 0k · 103k · 424k · 3.51M · **4.04M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.21 | 🟢 haiku | 00:38:57 | 00:39:04 | 0m06s | 0k | 0k | 31k | 34k | **66k** |
| ✅ claim T9.21 | 🟢 haiku | 00:39:05 | 00:40:03 | 0m57s | 0k | 0k | 31k | 34k | **66k** |
| ✅ ticket-writer T9.21 | 🔵 sonnet | 00:40:04 | 00:41:14 | 1m09s | 0k | 10k | 90k | 614k | **715k** |
| ✅ check TICKET.md T9.21 | 🟢 haiku | 00:41:14 | 00:41:20 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T9.21 | 🟣 opus | 00:41:21 | 00:53:36 | 12m15s | 0k | 90k | 172k | 2.72M | **2.98M** |
| ✅ plan.py write T9.21 | 🟢 haiku | 00:53:37 | 00:53:41 | 0m04s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md T9.21 | 🟢 haiku | 00:53:42 | 00:53:57 | 0m15s | 0k | 1k | 33k | 34k | **69k** |

### 2. ticket-run · 2026-12-31 01:01:06 to 04:09:43 · ⏱️ 3h08m36s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 01:01:06 | 01:01:49 | 0m42s | 2 |
| Waves | 01:01:50 | 01:50:45 | 48m55s | 22 |
| Verify | 01:50:46 | 03:19:27 | 1h28m41s | 11 |
| Review | 03:19:27 | 04:06:12 | 46m44s | 8 |
| Finish | 04:06:12 | 04:09:43 | 3m30s | 5 |

Tokens of this run: 0k · 294k · 3.00M · 21.71M · **25.00M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.21 | 🟢 haiku | 01:01:06 | 01:01:37 | 0m30s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/1 T9.21 | 🟢 haiku | 01:01:37 | 01:01:49 | 0m11s | 0k | 3k | 33k | 34k | **71k** |
| ✅ K01 test-writer | 🔵 sonnet | 01:01:50 | 01:02:22 | 0m31s | 0k | 3k | 47k | 175k | **226k** |
| ✅ K02 test-writer | 🔵 sonnet | 01:01:51 | 01:02:24 | 0m33s | 0k | 3k | 49k | 176k | **229k** |
| ✅ K03 test-writer | 🔵 sonnet | 01:01:51 | 01:02:26 | 0m35s | 0k | 3k | 44k | 178k | **226k** |
| ✅ K04 test-writer | 🔵 sonnet | 01:01:52 | 01:07:24 | 5m31s | 0k | 20k | 146k | 1.48M | **1.64M** |
| ✅ K05 test-writer | 🔵 sonnet | 01:01:53 | 01:04:50 | 2m57s | 0k | 22k | 139k | 1.33M | **1.50M** |
| ✅ K06 test-writer | 🔵 sonnet | 01:01:54 | 01:13:12 | 11m17s | 0k | 19k | 127k | 1.12M | **1.26M** |
| ✅ K07 test-writer | 🔵 sonnet | 01:01:55 | 01:13:42 | 11m46s | 0k | 16k | 109k | 1.09M | **1.22M** |
| ✅ K08 test-writer | 🔵 sonnet | 01:01:56 | 01:09:32 | 7m35s | 0k | 13k | 101k | 599k | **714k** |
| ✅ integrate Waves | 🟢 haiku | 01:13:46 | 01:14:03 | 0m16s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K09 implementer | 🔵 sonnet | 01:14:05 | 01:21:40 | 7m35s | 0k | 3k | 45k | 265k | **314k** |
| ✅ K10 implementer | 🔵 sonnet | 01:14:06 | 01:21:42 | 7m36s | 0k | 3k | 43k | 218k | **265k** |
| ✅ K11 implementer | 🔵 sonnet | 01:14:07 | 01:27:19 | 13m11s | 0k | 4k | 50k | 230k | **285k** |
| ✅ K15 implementer | 🔵 sonnet | 01:14:08 | 01:28:09 | 14m00s | 0k | 8k | 76k | 389k | **474k** |
| ✅ K16 implementer | 🔵 sonnet | 01:14:09 | 01:22:13 | 8m03s | 0k | 8k | 76k | 398k | **483k** |
| ✅ integrate Waves | 🟢 haiku | 01:28:09 | 01:30:53 | 2m43s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K12 implementer | 🔵 sonnet | 01:30:55 | 01:38:20 | 7m25s | 0k | 8k | 86k | 448k | **543k** |
| ✅ K13 implementer | 🔵 sonnet | 01:30:56 | 01:48:29 | 17m33s | 0k | 13k | 104k | 790k | **908k** |
| ✅ K14 implementer | 🔵 sonnet | 01:30:56 | 01:39:35 | 8m38s | 0k | 8k | 86k | 393k | **487k** |
| ✅ integrate Waves | 🟢 haiku | 01:48:29 | 01:48:43 | 0m13s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K17 doc-writer | 🟢 haiku | 01:48:45 | 01:50:37 | 1m51s | 0k | 16k | 96k | 1.83M | **1.94M** |
| ✅ K18 doc-writer | 🟢 haiku | 01:48:46 | 01:50:27 | 1m40s | 0k | 9k | 72k | 721k | **802k** |
| ✅ integrate Waves | 🟢 haiku | 01:50:37 | 01:50:45 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 01:50:46 | 02:27:06 | 36m20s | 0k | 0k | 62k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 02:27:06 | 02:27:19 | 0m12s | 0k | 3k | 35k | 34k | **73k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 02:27:20 | 02:29:44 | 2m23s | 0k | 2k | 51k | 230k | **284k** |
| ❌ K08 test-writer (fix) | 🔵 sonnet | 02:27:21 | 02:29:45 | 2m23s | 0k | 3k | 51k | 238k | **293k** |
| ✅ integrate Verify | 🟢 haiku | 02:29:45 | 02:29:53 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 02:29:55 | 02:30:34 | 0m38s | 0k | 1k | 44k | 180k | **227k** |
| ✅ integrate Verify | 🟢 haiku | 02:30:34 | 02:30:42 | 0m07s | 0k | 0k | 0k | 67k | **67k** |
| ✅ K08 test-writer (fix) | 🔵 sonnet | 02:30:44 | 02:42:26 | 11m41s | 0k | 3k | 47k | 284k | **335k** |
| ✅ integrate Verify | 🟢 haiku | 02:42:26 | 02:42:33 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 02:42:34 | 03:19:16 | 36m41s | 0k | 0k | 70k | 38k | **109k** |
| ✅ verdict page 0 | 🟢 haiku | 03:19:17 | 03:19:27 | 0m10s | 0k | 2k | 34k | 34k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 03:19:27 | 03:24:39 | 5m12s | 0k | 27k | 183k | 5.90M | **6.11M** |
| ✅ K18 doc-writer (fix) | 🟢 haiku | 03:24:40 | 03:25:15 | 0m34s | 0k | 5k | 57k | 553k | **615k** |
| ✅ integrate Review | 🟢 haiku | 03:25:16 | 03:25:22 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ READMEs of review fix 1 | 🟢 haiku | 03:25:23 | 03:25:33 | 0m10s | 0k | 2k | 34k | 34k | **71k** |
| ✅ readmes.py check after review fix 1 | 🟢 haiku | 03:25:34 | 03:25:38 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 03:25:39 | 04:05:26 | 39m47s | 0k | 0k | 76k | 33k | **110k** |
| ✅ verdict page 0 | 🟢 haiku | 04:05:27 | 04:05:36 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ reviewer round 2 | 🟣 opus | 04:05:37 | 04:06:12 | 0m34s | 0k | 2k | 56k | 191k | **250k** |
| ✅ events T9.21 | 🟢 haiku | 04:06:12 | 04:06:22 | 0m10s | 0k | 1k | 34k | 35k | **72k** |
| ✅ scribe T9.21 | 🟢 haiku | 04:06:24 | 04:06:51 | 0m27s | 0k | 5k | 50k | 171k | **227k** |
| ✅ explainer T9.21 | 🔵 sonnet | 04:06:24 | 04:09:31 | 3m07s | 0k | 29k | 177k | 1.39M | **1.59M** |
| ✅ docs check T9.21 1 | 🟢 haiku | 04:09:31 | 04:09:36 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T9.21 | 🟢 haiku | 04:09:37 | 04:09:43 | 0m05s | 0k | 0k | 32k | 34k | **67k** |

### 3. ticket-run · 2026-12-31 04:14:38 to 04:50:59 · ⏱️ 36m20s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 04:14:38 | 04:15:19 | 0m40s | 2 |
| Waves | | | not run | 0 |
| Verify | 04:15:19 | 04:50:33 | 35m13s | 2 |
| Review | | | not run | 0 |
| Finish | 04:50:33 | 04:50:59 | 0m26s | 3 |

Tokens of this run: 0k · 11k · 277k · 175k · **463k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.21 | 🟢 haiku | 04:14:38 | 04:15:08 | 0m29s | 0k | 3k | 36k | 35k | **76k** |
| ✅ outline 1/1 T9.21 | 🟢 haiku | 04:15:08 | 04:15:19 | 0m11s | 0k | 3k | 34k | 34k | **72k** |
| ✅ verifier round 1 | 🟢 haiku | 04:15:19 | 04:50:22 | 35m02s | 0k | 0k | 71k | 0k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 04:50:23 | 04:50:33 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ events T9.21 | 🟢 haiku | 04:50:33 | 04:50:47 | 0m13s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T9.21 1 | 🟢 haiku | 04:50:50 | 04:50:56 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| 🔄 integrator finish T9.21 | 🔵 sonnet | 04:50:57 | 04:50:59 | 0m01s | 0k | 0k | 35k | 0k | **35k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/module/qa/README.md`, `src/hscaffold/model/module/qa/README.md` | Line 487 reads 'The agent and it sees only', which needs fixing. Scenario step 5 still says 'an item is asked at most three times', but each ask can now start two agent runs through the call. The model README numbers the PersonaAnswer step '0.', which could be renumbered. |
| `docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md`, `docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md` | Alternative 2 of UC-F8-01 says to retry 'with the parse error', and alternative 2 of UC-F8-04 says to retry 'with the errors'. The call now retries with the same brief, as D59 and REQ-T06-20 require ('no own retry loop'), and a triage answer for another candidate is no longer retried. Record a question in 07-questions so the use cases and D59 agree, or have OneShotAgent feed the refusal back into its retry. |
| `src/hscaffold/conf/app.yaml`, `src/hscaffold/engine/orchestrator/run/agent/call/call.py` | DrawingAgent and ScenarioCompilerAgent used to run once. They now run up to twice, because OneShotAgent reads only agent.default. Once T9.30 merges, add agent.<kind> entries to call-retry (REQ-T06-21 criterion 3), as the plan suggested. |
| `src/hscaffold/model/module/adoption/inference/config/config.py`, `src/hscaffold/model/module/adoption/README.md` | Nothing reads InferenceConfig.timeout_s ('How long the agent may run') any more, because the convention-analyst kind's catalogue timeout (1800 s) applies. Either drop or deprecate the key, or give the call a per-call timeout. The model README row 'and its timeout' should say this. |
| `src/hscaffold/module/adoption/inference/inference/inference.py`, `src/hscaffold/module/adoption/screen/spec/agent/agent.py` | Some edge cases now print a different message with the same exit code. A plain-text answer to the inference now skips with 'The run of X failed...' where it used to say 'not structured data'. A drawing run that ends done with no structured result now says 'did not finish' where it used to say 'answered no page'. An inference write now surfaces SEAgentWriteRefused's message instead of SEInferenceFolderChangedError's. The plan accepted all three. Name them in IMPLEMENTATION.md. |
| `tests/module/adoption/screen/spec/drawing/drawing/helpers.py`, `tests/module/qa/verdict/triage/agent/test_agent.py` | In a Git checkout, a read-only call runs in a throwaway worktree, and that worktree copies only tracked files and untracked files that Git does not ignore. If the drawing's screenshots or the triage's evidence (qa/runs) are ignored, the agent cannot read them, or the call fails with SEScratchUnavailableError. Add a test inside Git with those files untracked or ignored, and decide what should happen. |
| `src/hscaffold/module/adoption/screen/spec/agent/agent.py` | drawing_tool now follows AgentRouting, so it may pick an AI tool of global scope, where it used to pick only project-scope tools. Confirm with the person, or keep the exclusion in the routing. |
| `src/hscaffold/model/module/adoption/screen/answer/answer.py`, `src/hscaffold/model/module/adoption/inference/answer/answer.py`, `src/hscaffold/model/module/qa/persona/answer/answer.py` | The validators quote the refused value with !r, which can be a whole page or persona records. OneShotAgent does not log these messages, but they travel in the exception chain and can reach a traceback. Consider naming only the type of the value. |
| `src/hscaffold/module/qa/persona/flow.py` | _adapter_for(config) is now called only for its SEPersonaToolMissing check, and its return value is thrown away. Rename it to a check, or use what it returns. |
| `tests/module/adoption/inference/inference/test_refusal.py` | The timeout test monkeypatches AgentRunRequestBuilder.timeout_for. A per-call timeout parameter on the one-shot call would remove the need for the patch. |
| `src/hscaffold/module/qa/README.md` | The README says the call retries 'a run that did not end done and an answer it refused' (persona step 6, triage step 6). That is true, but the code retries more than that. OneShotAgent.run wraps each attempt in AsyncCallGuard(SEAgentRunError, policy='agent.default'), so a timeout, an unreadable output or an unavailable tool is retried too. Only SEAgentNotDone and SEAgentAnswerInvalid become SEPersonaOutputInvalid or SEVerdictTriageInvalid after the last attempt. The other errors are raised as they are. One clause saying so would make the passage complete. |
