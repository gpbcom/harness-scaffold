# 🎫 T1.09: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📌 REQ-T05-05 Cursor](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md)
- [📌 REQ-T13-09 Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [📝 UC-F3-03 Install the AI coding tool files at project or global scope](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
- [📏 BR-F3-01 A managed file belongs to the tool](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)
- [📏 BR-F3-05 What belongs to one repository never goes to the global scope](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [🗃️ E-F3-03 Installation scope](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)
- [📜 D7 AI coding tools of the first release](../../specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)
- [📜 D24 Project or global scope for the AI coding tool](../../specs/06-decisions/product/d24-project-or-global-scope.md)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [⚙️ T5 AI coding tool adapters](../../specs/03-technical/t05-ai-coding-tool-adapters/README.md)
- [⚙️ T13 AI tool settings and hooks](../../specs/03-technical/t13-ai-tool-settings-and-hooks/README.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-04 20:28 | Plan written: 8 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-06 11:26 | Plan written: 7 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-06 11:32 | Plan fixed: 7 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-06 11:32 | Plan check failed: 3 problems | ticket-plan | ⚠️ |
| 2026-12-06 11:34 | Interfaces of K02 to K06 copied into their briefs, plan check passes | main session | ⏳ Awaiting approval |
| 2026-12-06 12:10 | Plan written: 12 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-06 12:28 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-06 13:35 | Plan changed: entry-point group hscaffold.ai_tools, as the packaging standard refuses hyphens (D38, #201) | owner | 🟢 Approved (TKT-11) |
| 2026-12-06 14:12 | 📝 Plan amended: _tier_models, _version and forbidden_actions come from the base AiToolAdapter (T1.07 K13), the adapter only sets TIER_MODELS and FORBIDDEN_ACTIONS (Cursor keeps its own _version) | owner, 2026-12-06 | 🟢 approved, plan checks pass |
| 2026-12-06 14:17 | 📝 Plan amended: no registration here (pyproject.toml, uv.lock, registry tests and the ai README move to T1.11), area narrowed to its own tests folder, so T1.08, T1.09 and T1.12 run in parallel (#203) | owner, 2026-12-06 | 🟢 approved, plan and ticket checks pass |
| 2026-12-06 14:49 | Integrate (Waves) | runner | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-06 14:49 | Wave 1: 6 of 6 tasks done | workers | ✅ |
| 2026-12-06 14:49 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-06 14:49 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-06 14:49 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-06 14:49 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-06 14:49 | Wave 4: src/hscaffold/adapters/ai/README.md blocks K12 and no task of the plan owns it, plan change needed | workflow | ⛔ |
| 2026-12-06 14:49 | Wave 4: 0 of 1 tasks done | workers | ❌ |
| 2026-12-06 14:49 | Stopped in wave 4: K12 not done | workflow | ❌ |
| 2026-12-06 14:56 | 📝 Plan amended: K12 writes the Cursor README only; src/hscaffold/adapters/ai/README.md is T1.12's, and T1.11 names Cursor there | owner, 2026-12-06 | 🟢 approved, plan checks pass |
| 2026-12-06 15:04 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-06 15:04 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-06 15:04 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-06 15:04 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-06 15:04 | Verify 2 | verifier | ✅ passed |
| 2026-12-06 15:04 | Review 1 (full) | reviewer | ✅ 0 blocking, 4 follow-ups |
| 2026-12-06 15:04 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-06 15:09 | 🟢 Push approved | owner | Code review passed on 2026-12-06; follow-ups to the backlog |
| 2026-12-06 15:10 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-06 15:10 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/adapters/ai/cursor/README.md` | Under 'Business logic', the line 'The guard hooks refuse on failure' says D7 sets the forbidden actions (git commit, merge, rebase, stash, reset, push). D7 only chooses the tools of the first release. Cite where the list really comes from (REQ-T13-09 criterion 2, REQ-T08-04, or `AiToolAdapter.FORBIDDEN_ACTIONS`) or drop the citation. Also, 'Related documentation' calls only `claude_code/` and `codex/` 'the adapters of the first release', but D7 counts Cursor among them too; reword it. Owner: K12. |
| `src/hscaffold/adapters/ai/cursor/templates/cursor/hooks.json`, `src/hscaffold/adapters/ai/cursor/templates/grok/hooks/hscaffold.json` | Grok Build reads `.cursor/` as well as `.grok/`, so `guard-git`, `format-edited` and `check-touched` each run twice under grok. REQ-T13-09 criterion 5 requires that running them twice changes nothing. That is a property of the hook commands, which arrive in T1.10/T1.11. Write it down there, with a test, so it is not lost. Owner: K09, for T1.11. |
| `tests/adapters/ai/cursor/templates/test_templates_catalog.py`, `tests/adapters/ai/cursor/templates/test_templates_rendering.py`, `tests/adapters/ai/cursor/templates/test_templates_generation.py` | All three files load `templates.yaml` themselves, and they type the entries differently (`Dict[str, JsonValue]` in one file, `Dict[str, str]` in the other two). Move the loader into `tests/adapters/ai/cursor/templates/helpers.py` with one typing. Owner: K06. |
| `tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_lacks.py`, `tests/adapters/ai/cursor/outputs/test_output_reader.py` | `_tree` and `_paths` are module-level helper functions, and `SECRET` is a module-level constant. The scanner checks `src/` only and the Codex tests do the same, so nothing fails. For the AGENT.md shape, move them into the test class (a `ClassVar` and private methods) or into a `helpers.py`. Owner: K01, K04. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T1.09` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-04 20:18:23 |
| 🕒 Last activity | 2026-12-06 15:11:18 |
| ⏱️ **Overall ticket time** (first start to last activity) | **42h52m55s** |
| 🤖 Time with agents working (sum of runs) | 1h08m14s |
| ⏸️ Time between runs (approvals, fixes) | 41h44m40s |
| 🔁 Workflow runs | 6 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **23.72M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 30k · 182k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 305k | 1.96M | 7.62M | **9.88M** |
| 🔵 sonnet | 0k | 92k | 763k | 4.00M | **4.85M** |
| 🟣 opus | 0k | 309k | 595k | 8.09M | **8.99M** |
| **All models** | 0k | 707k | 3.31M | 19.70M | **23.72M** |

### 1. ticket-plan · 2026-12-04 20:18:23 to 20:28:38 · ⏱️ 10m15s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:18:23 | 20:19:25 | 1m01s | 2 |
| Check | 20:19:25 | 20:19:29 | 0m03s | 1 |
| Plan | 20:19:29 | 20:26:46 | 7m17s | 1 |
| Write | 20:26:46 | 20:28:38 | 1m51s | 2 |

Tokens of this run: 0k · 96k · 373k · 2.14M · **2.61M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T1.09 | 🟢 haiku | 20:18:23 | 20:18:27 | 0m04s | 0k | 0k | 28k | 32k | **61k** |
| ✅ ticket-writer T1.09 | 🔵 sonnet | 20:18:28 | 20:19:25 | 0m56s | 0k | 9k | 72k | 493k | **575k** |
| ✅ check TICKET.md T1.09 | 🟢 haiku | 20:19:25 | 20:19:29 | 0m03s | 0k | 0k | 29k | 32k | **62k** |
| ✅ planner T1.09 | 🟣 opus | 20:19:29 | 20:26:46 | 7m17s | 0k | 57k | 103k | 1.08M | **1.24M** |
| ✅ scribe T1.09 | 🟢 haiku | 20:26:46 | 20:28:22 | 1m35s | 0k | 27k | 108k | 475k | **611k** |
| ✅ check PLAN.md T1.09 | 🟢 haiku | 20:28:22 | 20:28:38 | 0m15s | 0k | 1k | 30k | 32k | **64k** |

### 2. ticket-plan · 2026-12-06 11:15:03 to 11:33:00 · ⏱️ 17m57s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 11:15:03 | 11:15:20 | 0m16s | 2 |
| Check | 11:15:20 | 11:15:24 | 0m04s | 1 |
| Plan | 11:15:26 | 11:24:37 | 9m10s | 1 |
| Write | 11:24:37 | 11:33:00 | 8m23s | 6 |

Tokens of this run: 0k · 173k · 666k · 4.53M · **5.37M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T1.09 | 🟢 haiku | 11:15:03 | 11:15:08 | 0m05s | 0k | 0k | 28k | 32k | **61k** |
| ✅ ticket-writer T1.09 | 🔵 sonnet | 11:15:09 | 11:15:20 | 0m10s | 0k | 1k | 39k | 74k | **115k** |
| ✅ check TICKET.md T1.09 | 🟢 haiku | 11:15:20 | 11:15:24 | 0m04s | 0k | 0k | 29k | 32k | **62k** |
| ✅ planner T1.09 | 🟣 opus | 11:15:26 | 11:24:37 | 9m10s | 0k | 68k | 138k | 2.02M | **2.22M** |
| ✅ scribe T1.09 | 🟢 haiku | 11:24:37 | 11:26:21 | 1m43s | 0k | 33k | 128k | 423k | **584k** |
| ✅ check PLAN.md T1.09 | 🟢 haiku | 11:26:21 | 11:26:29 | 0m07s | 0k | 1k | 33k | 30k | **65k** |
| ✅ planner fix T1.09 | 🟣 opus | 11:26:29 | 11:31:09 | 4m39s | 0k | 37k | 104k | 1.00M | **1.15M** |
| ✅ scribe fix T1.09 | 🟢 haiku | 11:31:09 | 11:32:49 | 1m40s | 0k | 27k | 105k | 852k | **984k** |
| ✅ check PLAN.md fix T1.09 | 🟢 haiku | 11:32:50 | 11:32:57 | 0m06s | 0k | 1k | 30k | 32k | **65k** |
| ✅ event plan check T1.09 | 🟢 haiku | 11:32:57 | 11:33:00 | 0m03s | 0k | 0k | 29k | 32k | **61k** |

### 3. ticket-plan · 2026-12-06 11:46:29 to 12:10:41 · ⏱️ 24m12s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 11:46:29 | 11:46:48 | 0m19s | 2 |
| Check | 11:46:48 | 11:46:53 | 0m04s | 1 |
| Plan | 11:46:54 | 12:02:47 | 15m53s | 1 |
| Write | 12:02:47 | 12:10:41 | 7m54s | 2 |

Tokens of this run: 0k · 291k · 611k · 5.26M · **6.17M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T1.09 | 🟢 haiku | 11:46:29 | 11:46:34 | 0m05s | 0k | 0k | 31k | 29k | **61k** |
| ✅ ticket-writer T1.09 | 🔵 sonnet | 11:46:35 | 11:46:48 | 0m13s | 0k | 2k | 47k | 103k | **153k** |
| ✅ check TICKET.md T1.09 | 🟢 haiku | 11:46:48 | 11:46:53 | 0m04s | 0k | 0k | 29k | 32k | **62k** |
| ✅ planner T1.09 | 🟣 opus | 11:46:54 | 12:02:47 | 15m53s | 0k | 130k | 134k | 1.67M | **1.94M** |
| ✅ scribe T1.09 | 🟢 haiku | 12:02:47 | 12:10:30 | 7m42s | 0k | 157k | 338k | 3.39M | **3.89M** |
| ✅ check PLAN.md T1.09 | 🟢 haiku | 12:10:31 | 12:10:41 | 0m10s | 0k | 1k | 30k | 32k | **64k** |

### 4. ticket-run · 2026-12-06 14:42:58 to 14:49:29 · ⏱️ 6m31s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:42:58 | 14:43:20 | 0m21s | 4 |
| Waves | 14:43:20 | 14:49:29 | 6m09s | 14 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 89k · 806k · 3.81M · **4.70M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T1.09 | 🟢 haiku | 14:42:58 | 14:43:13 | 0m15s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 1/3 T1.09 | 🟢 haiku | 14:43:13 | 14:43:18 | 0m04s | 0k | 0k | 29k | 32k | **62k** |
| ✅ outline 2/3 T1.09 | 🟢 haiku | 14:43:13 | 14:43:19 | 0m05s | 0k | 0k | 29k | 32k | **62k** |
| ✅ outline 3/3 T1.09 | 🟢 haiku | 14:43:13 | 14:43:20 | 0m06s | 0k | 1k | 29k | 32k | **63k** |
| ✅ K01 test-writer | 🔵 sonnet | 14:43:20 | 14:44:07 | 0m46s | 0k | 5k | 45k | 360k | **411k** |
| ✅ K02 test-writer | 🔵 sonnet | 14:43:20 | 14:44:37 | 1m16s | 0k | 11k | 61k | 399k | **472k** |
| ✅ K03 test-writer | 🔵 sonnet | 14:43:20 | 14:44:07 | 0m46s | 0k | 5k | 49k | 264k | **319k** |
| ✅ K04 test-writer | 🔵 sonnet | 14:43:21 | 14:44:16 | 0m55s | 0k | 6k | 54k | 377k | **438k** |
| ✅ K05 test-writer | 🔵 sonnet | 14:43:21 | 14:43:46 | 0m25s | 0k | 2k | 47k | 166k | **216k** |
| ✅ K06 test-writer | 🔵 sonnet | 14:43:21 | 14:44:45 | 1m23s | 0k | 13k | 60k | 424k | **497k** |
| ✅ integrate Waves | 🟢 haiku | 14:44:45 | 14:44:50 | 0m05s | 0k | 0k | 29k | 32k | **62k** |
| ✅ K08 implementer | 🔵 sonnet | 14:44:51 | 14:45:17 | 0m26s | 0k | 2k | 40k | 114k | **158k** |
| ✅ K09 implementer | 🔵 sonnet | 14:44:51 | 14:45:53 | 1m02s | 0k | 8k | 52k | 472k | **532k** |
| ✅ integrate Waves | 🟢 haiku | 14:45:53 | 14:46:22 | 0m29s | 0k | 0k | 29k | 32k | **62k** |
| ✅ K10 implementer | 🔵 sonnet | 14:46:23 | 14:47:44 | 1m21s | 0k | 13k | 63k | 379k | **455k** |
| ✅ integrate Waves | 🟢 haiku | 14:47:52 | 14:48:21 | 0m28s | 0k | 0k | 30k | 32k | **63k** |
| ❌ K12 doc-writer | 🟢 haiku | 14:48:21 | 14:49:18 | 0m56s | 0k | 11k | 62k | 553k | **627k** |
| ✅ adopt Wave 4 | 🟢 haiku | 14:49:18 | 14:49:22 | 0m04s | 0k | 0k | 29k | 33k | **63k** |
| ✅ events T1.09 | 🟢 haiku | 14:49:23 | 14:49:29 | 0m06s | 0k | 1k | 31k | 33k | **65k** |

### 5. ticket-run · 2026-12-06 14:58:22 to 15:05:38 · ⏱️ 7m16s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:58:22 | 14:58:43 | 0m21s | 4 |
| Waves | 14:58:44 | 14:59:35 | 0m51s | 2 |
| Verify | 14:59:35 | 15:01:39 | 2m03s | 4 |
| Review | 15:01:40 | 15:04:33 | 2m53s | 1 |
| Finish | 15:04:33 | 15:05:38 | 1m04s | 5 |

Tokens of this run: 0k · 50k · 616k · 3.69M · **4.35M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T1.09 | 🟢 haiku | 14:58:22 | 14:58:37 | 0m15s | 0k | 1k | 32k | 33k | **68k** |
| ✅ outline 1/3 T1.09 | 🟢 haiku | 14:58:37 | 14:58:42 | 0m04s | 0k | 0k | 30k | 33k | **63k** |
| ✅ outline 2/3 T1.09 | 🟢 haiku | 14:58:37 | 14:58:42 | 0m04s | 0k | 0k | 30k | 33k | **63k** |
| ✅ outline 3/3 T1.09 | 🟢 haiku | 14:58:37 | 14:58:43 | 0m06s | 0k | 1k | 30k | 33k | **64k** |
| ✅ K12 doc-writer | 🟢 haiku | 14:58:44 | 14:59:30 | 0m45s | 0k | 9k | 53k | 387k | **450k** |
| ✅ integrate Waves | 🟢 haiku | 14:59:30 | 14:59:35 | 0m04s | 0k | 0k | 29k | 33k | **63k** |
| ✅ verifier round 1 | 🟢 haiku | 14:59:35 | 15:00:26 | 0m50s | 0k | 1k | 31k | 37k | **70k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 15:00:26 | 15:00:44 | 0m17s | 0k | 1k | 40k | 111k | **153k** |
| ✅ integrate Verify | 🟢 haiku | 15:00:45 | 15:00:49 | 0m04s | 0k | 0k | 29k | 33k | **63k** |
| ✅ verifier round 2 | 🟢 haiku | 15:00:50 | 15:01:39 | 0m49s | 0k | 0k | 2k | 64k | **67k** |
| ✅ reviewer round 1 | 🟣 opus | 15:01:40 | 15:04:33 | 2m53s | 0k | 15k | 115k | 2.32M | **2.45M** |
| ✅ events T1.09 | 🟢 haiku | 15:04:33 | 15:04:39 | 0m05s | 0k | 0k | 30k | 33k | **65k** |
| ✅ scribe T1.09 | 🟢 haiku | 15:04:39 | 15:05:05 | 0m25s | 0k | 5k | 41k | 253k | **301k** |
| ✅ explainer T1.09 | 🔵 sonnet | 15:04:39 | 15:05:31 | 0m52s | 0k | 8k | 58k | 213k | **281k** |
| ✅ docs check T1.09 1 | 🟢 haiku | 15:05:31 | 15:05:34 | 0m03s | 0k | 0k | 29k | 33k | **63k** |
| ✅ timings T1.09 | 🟢 haiku | 15:05:35 | 15:05:38 | 0m03s | 0k | 0k | 29k | 33k | **63k** |

### 6. ticket-run · 2026-12-06 15:09:16 to 15:11:18 · ⏱️ 2m01s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:09:16 | 15:09:39 | 0m22s | 4 |
| Waves | | | not run | 0 |
| Verify | 15:09:39 | 15:10:27 | 0m48s | 1 |
| Review | | | not run | 0 |
| Finish | 15:10:28 | 15:11:18 | 0m50s | 3 |

Tokens of this run: 0k · 6k · 240k · 272k · **519k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T1.09 | 🟢 haiku | 15:09:16 | 15:09:32 | 0m15s | 0k | 1k | 31k | 33k | **67k** |
| ✅ outline 1/3 T1.09 | 🟢 haiku | 15:09:32 | 15:09:37 | 0m04s | 0k | 0k | 29k | 32k | **63k** |
| ✅ outline 2/3 T1.09 | 🟢 haiku | 15:09:32 | 15:09:37 | 0m04s | 0k | 0k | 29k | 32k | **63k** |
| ✅ outline 3/3 T1.09 | 🟢 haiku | 15:09:32 | 15:09:39 | 0m06s | 0k | 1k | 30k | 32k | **64k** |
| ✅ verifier round 1 | 🟢 haiku | 15:09:39 | 15:10:27 | 0m48s | 0k | 0k | 29k | 36k | **66k** |
| ✅ events T1.09 | 🟢 haiku | 15:10:28 | 15:10:33 | 0m05s | 0k | 0k | 29k | 32k | **62k** |
| ✅ docs check T1.09 1 | 🟢 haiku | 15:10:34 | 15:10:38 | 0m03s | 0k | 0k | 29k | 32k | **62k** |
| ✅ integrator finish T1.09 | 🔵 sonnet | 15:10:38 | 15:11:18 | 0m40s | 0k | 0k | 30k | 38k | **69k** |
<!-- /timings -->
