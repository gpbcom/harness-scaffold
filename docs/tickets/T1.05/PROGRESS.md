# 🎫 T1.05: AI coding tool adapter interface and its two scopes

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [🗃️ E-F3-03 Installation scope](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [📏 BR-F3-05 What belongs to one repository never goes to the global scope](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [📝 UC-F3-03 Install the AI coding tool files at project or global scope](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
- [📜 D24 Project or global scope for the AI coding tool](../../specs/06-decisions/product/d24-project-or-global-scope.md)
- [📜 D7 AI coding tools of the first release](../../specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)
- [⚙️ T5 AI coding tool adapters](../../specs/03-technical/t05-ai-coding-tool-adapters/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-04 20:34 | Plan written: 10 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-04 20:46 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-04 21:12 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-04 21:12 | Wave 1: 5 of 5 tasks done | workers | ✅ |
| 2026-12-04 21:12 | Wave 2: 1 blocking file(s) sent to their owners: tests/models/ai_adapters/file_specs/test_file_spec.py | workers | 🔁 |
| 2026-12-04 21:12 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-04 21:12 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-04 21:12 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-04 21:12 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-04 21:12 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-04 21:12 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-04 21:12 | Verify 1 | verifier | ❌ 4 failures |
| 2026-12-04 21:12 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-04 21:12 | Verify 2 | verifier | ❌ 1 failures |
| 2026-12-04 21:12 | Stopped: checks failing. Open: pytest tests: > error = exception_class(self.CAUSE, self.ACTION) ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ E TypeError: SEAdapterError.__init__() missing 1 required positional argument: 'action' tests/exceptions/test_except | workflow | ❌ |
| 2026-12-04 21:12 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T1.05 continues it | workflow | ⚠️ |
| 2026-12-04 21:14 | No task owned tests/exceptions/test_exception_catalog.py: given to K03 | test-writer | ➕ added |
| 2026-12-04 21:14 | Plan change approved by the person: tests/exceptions/test_exception_catalog.py given to K03, which adapts it to exceptions with extra parameters; SEAdapterError keeps adapter_id required (I-T05-01) | 👤 person | 🟢 Approved |
| 2026-12-04 21:18 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-04 21:18 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-04 21:18 | Verify 2 | verifier | ✅ passed |
| 2026-12-04 21:18 | Review 1 (full) | reviewer | ✅ 0 blocking, 5 follow-ups |
| 2026-12-04 21:18 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-04 22:02 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-04 22:02 | Verify 1 (1 not applicable) | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T1.05` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-04 20:18:23 |
| 🕒 Last activity | 2026-12-04 22:03:34 |
| ⏱️ **Overall ticket time** (first start to last activity) | **1h45m11s** |
| 🤖 Time with agents working (sum of runs) | 36m11s |
| ⏸️ Time between runs (approvals, fixes) | 1h09m00s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **12.83M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 30k · 98k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 115k | 1.24M | 1.98M | **3.34M** |
| 🔵 sonnet | 0k | 188k | 902k | 5.87M | **6.96M** |
| 🟣 opus | 0k | 109k | 248k | 2.17M | **2.53M** |
| **All models** | 0k | 413k | 2.39M | 10.02M | **12.83M** |

### 1. ticket-plan · 2026-12-04 20:18:23 to 20:34:49 · ⏱️ 16m26s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:18:23 | 20:19:13 | 0m50s | 2 |
| Check | 20:19:13 | 20:19:17 | 0m03s | 1 |
| Plan | 20:19:17 | 20:31:24 | 12m06s | 1 |
| Write | 20:31:24 | 20:34:49 | 3m24s | 2 |

Tokens of this run: 0k · 174k · 452k · 2.02M · **2.65M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T1.05 | 🟢 haiku | 20:18:23 | 20:18:27 | 0m04s | 0k | 0k | 28k | 32k | **61k** |
| ✅ ticket-writer T1.05 | 🔵 sonnet | 20:18:28 | 20:19:13 | 0m45s | 0k | 7k | 60k | 335k | **402k** |
| ✅ check TICKET.md T1.05 | 🟢 haiku | 20:19:13 | 20:19:17 | 0m03s | 0k | 0k | 29k | 32k | **62k** |
| ✅ planner T1.05 | 🟣 opus | 20:19:17 | 20:31:24 | 12m06s | 0k | 96k | 139k | 1.22M | **1.45M** |
| ✅ scribe T1.05 | 🟢 haiku | 20:31:24 | 20:34:37 | 3m13s | 0k | 67k | 163k | 372k | **604k** |
| ✅ check PLAN.md T1.05 | 🟢 haiku | 20:34:38 | 20:34:49 | 0m11s | 0k | 1k | 30k | 32k | **64k** |

### 2. ticket-run · 2026-12-04 20:59:17 to 21:12:18 · ⏱️ 13m00s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 20:59:17 | 20:59:41 | 0m23s | 4 |
| Waves | 20:59:42 | 21:10:45 | 11m03s | 18 |
| Verify | 21:10:45 | 21:12:10 | 1m24s | 5 |
| Review | | | not run | 0 |
| Finish | 21:12:10 | 21:12:18 | 0m08s | 1 |

Tokens of this run: 0k · 190k · 1.16M · 5.79M · **7.14M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T1.05 | 🟢 haiku | 20:59:17 | 20:59:34 | 0m17s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 1/3 T1.05 | 🟢 haiku | 20:59:35 | 20:59:40 | 0m04s | 0k | 0k | 29k | 32k | **63k** |
| ✅ outline 2/3 T1.05 | 🟢 haiku | 20:59:35 | 20:59:40 | 0m05s | 0k | 1k | 29k | 32k | **63k** |
| ✅ outline 3/3 T1.05 | 🟢 haiku | 20:59:35 | 20:59:41 | 0m06s | 0k | 1k | 30k | 32k | **64k** |
| ✅ K01 test-writer | 🔵 sonnet | 20:59:42 | 21:00:53 | 1m11s | 0k | 12k | 53k | 385k | **451k** |
| ✅ K02 test-writer | 🔵 sonnet | 20:59:42 | 21:01:01 | 1m18s | 0k | 14k | 57k | 274k | **346k** |
| ✅ K03 test-writer | 🔵 sonnet | 20:59:42 | 21:01:15 | 1m33s | 0k | 17k | 63k | 435k | **516k** |
| ✅ K04 test-writer | 🔵 sonnet | 20:59:42 | 21:01:10 | 1m27s | 0k | 16k | 59k | 382k | **458k** |
| ✅ K05 test-writer | 🔵 sonnet | 20:59:42 | 21:01:25 | 1m42s | 0k | 17k | 66k | 514k | **598k** |
| ✅ integrate Waves | 🟢 haiku | 21:01:25 | 21:01:31 | 0m05s | 0k | 0k | 29k | 32k | **62k** |
| ✅ K06 implementer | 🔵 sonnet | 21:01:31 | 21:03:34 | 2m02s | 0k | 21k | 63k | 457k | **542k** |
| ❌ K07 implementer | 🔵 sonnet | 21:01:31 | 21:03:20 | 1m48s | 0k | 17k | 61k | 568k | **646k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 21:03:40 | 21:03:57 | 0m17s | 0k | 1k | 32k | 149k | **183k** |
| ✅ integrate Waves | 🟢 haiku | 21:03:57 | 21:04:02 | 0m04s | 0k | 0k | 29k | 32k | **62k** |
| ✅ K07 implementer | 🔵 sonnet | 21:04:02 | 21:05:34 | 1m32s | 0k | 13k | 57k | 613k | **685k** |
| ✅ integrate Waves | 🟢 haiku | 21:05:40 | 21:05:55 | 0m14s | 0k | 0k | 29k | 32k | **63k** |
| ✅ K08 implementer | 🔵 sonnet | 21:05:55 | 21:08:00 | 2m05s | 0k | 20k | 62k | 657k | **741k** |
| ✅ integrate Waves | 🟢 haiku | 21:08:06 | 21:08:22 | 0m16s | 0k | 0k | 29k | 32k | **63k** |
| ✅ K09 implementer | 🔵 sonnet | 21:08:22 | 21:09:38 | 1m15s | 0k | 12k | 51k | 325k | **390k** |
| ✅ integrate Waves | 🟢 haiku | 21:09:44 | 21:09:59 | 0m15s | 0k | 0k | 29k | 32k | **63k** |
| ✅ K10 doc-writer | 🟢 haiku | 21:10:00 | 21:10:41 | 0m40s | 0k | 8k | 55k | 307k | **370k** |
| ✅ integrate Waves | 🟢 haiku | 21:10:41 | 21:10:45 | 0m04s | 0k | 0k | 29k | 32k | **62k** |
| ✅ verifier round 1 | 🟢 haiku | 21:10:45 | 21:11:17 | 0m31s | 0k | 1k | 37k | 32k | **70k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 21:11:17 | 21:11:32 | 0m15s | 0k | 1k | 35k | 111k | **147k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 21:11:17 | 21:11:32 | 0m15s | 0k | 1k | 35k | 112k | **149k** |
| ✅ integrate Verify | 🟢 haiku | 21:11:33 | 21:11:37 | 0m04s | 0k | 0k | 29k | 32k | **62k** |
| ✅ verifier round 2 | 🟢 haiku | 21:11:37 | 21:12:10 | 0m32s | 0k | 1k | 3k | 64k | **68k** |
| ✅ events T1.05 | 🟢 haiku | 21:12:10 | 21:12:18 | 0m08s | 0k | 2k | 32k | 33k | **68k** |

### 3. ticket-run · 2026-12-04 21:14:56 to 21:20:05 · ⏱️ 5m09s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 21:14:56 | 21:15:20 | 0m24s | 4 |
| Waves | | | not run | 0 |
| Verify | 21:15:20 | 21:16:48 | 1m27s | 4 |
| Review | 21:16:48 | 21:18:43 | 1m55s | 1 |
| Finish | 21:18:44 | 21:20:05 | 1m21s | 5 |

Tokens of this run: 0k · 41k · 540k · 1.94M · **2.52M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T1.05 | 🟢 haiku | 21:14:56 | 21:15:13 | 0m16s | 0k | 1k | 31k | 33k | **67k** |
| ✅ outline 1/3 T1.05 | 🟢 haiku | 21:15:13 | 21:15:18 | 0m05s | 0k | 0k | 30k | 32k | **63k** |
| ✅ outline 2/3 T1.05 | 🟢 haiku | 21:15:13 | 21:15:18 | 0m05s | 0k | 1k | 30k | 32k | **63k** |
| ✅ outline 3/3 T1.05 | 🟢 haiku | 21:15:13 | 21:15:20 | 0m07s | 0k | 1k | 30k | 32k | **64k** |
| ✅ verifier round 1 | 🟢 haiku | 21:15:20 | 21:15:52 | 0m31s | 0k | 0k | 3k | 63k | **68k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 21:15:52 | 21:16:12 | 0m20s | 0k | 1k | 34k | 155k | **192k** |
| ✅ integrate Verify | 🟢 haiku | 21:16:13 | 21:16:17 | 0m04s | 0k | 0k | 29k | 32k | **63k** |
| ✅ verifier round 2 | 🟢 haiku | 21:16:18 | 21:16:48 | 0m30s | 0k | 0k | 29k | 36k | **67k** |
| ✅ reviewer round 1 | 🟣 opus | 21:16:48 | 21:18:43 | 1m55s | 0k | 12k | 108k | 951k | **1.07M** |
| ✅ events T1.05 | 🟢 haiku | 21:18:44 | 21:18:48 | 0m04s | 0k | 0k | 30k | 33k | **64k** |
| ✅ scribe T1.05 | 🟢 haiku | 21:18:48 | 21:19:17 | 0m28s | 0k | 7k | 46k | 116k | **170k** |
| ✅ explainer T1.05 | 🔵 sonnet | 21:18:48 | 21:19:57 | 1m09s | 0k | 10k | 75k | 354k | **440k** |
| ✅ docs check T1.05 1 | 🟢 haiku | 21:19:57 | 21:20:01 | 0m03s | 0k | 0k | 29k | 32k | **62k** |
| ✅ timings T1.05 | 🟢 haiku | 21:20:02 | 21:20:05 | 0m03s | 0k | 0k | 29k | 32k | **62k** |

### 4. ticket-run · 2026-12-04 22:01:59 to 22:03:34 · ⏱️ 1m35s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 22:01:59 | 22:02:26 | 0m26s | 4 |
| Waves | | | not run | 0 |
| Verify | 22:02:26 | 22:02:55 | 0m28s | 1 |
| Review | | | not run | 0 |
| Finish | 22:02:55 | 22:03:34 | 0m39s | 3 |

Tokens of this run: 0k · 7k · 240k · 272k · **520k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T1.05 | 🟢 haiku | 22:01:59 | 22:02:18 | 0m18s | 0k | 1k | 31k | 33k | **67k** |
| ✅ outline 1/3 T1.05 | 🟢 haiku | 22:02:18 | 22:02:24 | 0m05s | 0k | 1k | 29k | 32k | **63k** |
| ✅ outline 2/3 T1.05 | 🟢 haiku | 22:02:18 | 22:02:25 | 0m06s | 0k | 1k | 29k | 32k | **63k** |
| ✅ outline 3/3 T1.05 | 🟢 haiku | 22:02:18 | 22:02:26 | 0m08s | 0k | 1k | 30k | 32k | **64k** |
| ✅ verifier round 1 | 🟢 haiku | 22:02:26 | 22:02:55 | 0m28s | 0k | 0k | 29k | 36k | **66k** |
| ✅ events T1.05 | 🟢 haiku | 22:02:55 | 22:03:00 | 0m05s | 0k | 0k | 29k | 32k | **62k** |
| ✅ docs check T1.05 1 | 🟢 haiku | 22:03:01 | 22:03:05 | 0m03s | 0k | 0k | 29k | 32k | **62k** |
| ✅ integrator finish T1.05 | 🔵 sonnet | 22:03:05 | 22:03:34 | 0m29s | 0k | 0k | 30k | 38k | **69k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/adapters/ai/README.md` `src/hscaffold/models/README.md` | src/hscaffold/adapters/ai/README.md is still the P0 placeholder and does not mention the new AiToolAdapter interface (ai_tool_adapter.py). src/hscaffold/models/README.md lists only config/, managed/ and registry/, so the new ai_adapters/ and agent_runs/ domains are missing. Neither README states anything false. models/README.md also sits in another ticket's uncommitted work, so update it after that ticket lands. |
| `tests/contracts/README.md` | In the Mermaid diagram, the arrow `project[ProjectOnlyAiToolAdapter] --> conftest` suggests conftest.py parametrises the suite over the project-only fake. It does not: only FakeAiToolAdapter and the registry adapters are collected, and the project-only fake is used only by test_ai_adapter_contract_failures.py. Draw it as a dashed edge to the failure tests, like SilentAiToolAdapter. The Code graph section also says the graph is drawn 'its tests left out', but this folder is all tests and the graph shows TestAiAdapterContract. Reword that sentence. |
| `src/hscaffold/adapters/ai/ai_tool_adapter.py` | The Raises: sections of target_path() and files() leave out SEAdapterScopeUnsupported, which both raise through self.scope(). I-T05-01 lists that error for both operations. Add it to both docstrings. |
| `tests/contracts/ai_adapters/ai_adapter_contract.py` | `RequestBuilder = Callable[...]` is a type alias at module level, not a type variable. The scanner did not catch it. Write the Callable type in the signature of check_headless_commands, or make it a ClassVar of AiAdapterContract. |
| `tests/contracts/ai_adapters/ai_adapter_contract.py` `tests/contracts/ai_adapters/conftest.py` | The contract suite does not check read_output yet. By the plan's accepted assumption, that check comes with the first real adapter (T1.06 to T1.09). Add a check_read_output there, taking each adapter's stand-in output, so it is not lost. Also, check_undeclared_scope's 'nothing was written' check can never fail, because the adapter is never given project_folder or home_folder. Either give the folders to the adapter or drop the check. |
