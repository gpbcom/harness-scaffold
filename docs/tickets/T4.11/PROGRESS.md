# 🎫 T4.11: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T04-04](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md)
- [🔌 I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [GitLab adapter](../../technical/adapters/gitlab.md#credential)
- [📌 REQ-T04-01 One interface for every project-management tool](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [📌 REQ-T04-05 Columns mapped in `harness.yaml`](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)
- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📌 REQ-T03-03 GitLab](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📌 REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [📝 UC-F6-01 Create the board from the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📜 D6 Project-management tools of the first release](../../specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)
- [📜 D19 Credentials in the OS keyring, overridden by environment variables](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-17 16:08 | Plan written: 17 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-17 16:15 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-17 17:59 | Integrate (Waves) | runner | ✅ 9 integrated, 0 blocked, not committed |
| 2026-12-17 17:59 | Wave 1: 9 of 9 tasks done | workers | ✅ |
| 2026-12-17 17:59 | Wave 2: 1 blocking file(s) sent to their owners: tests/extension/adapter/pm/gitlab/reader/test_reader.py | workers | 🔁 |
| 2026-12-17 17:59 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-17 17:59 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-17 17:59 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-17 17:59 | Wave 3: 1 blocking file(s) sent to their owners: tests/extension/adapter/pm/gitlab/board/test_board.py | workers | 🔁 |
| 2026-12-17 17:59 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-17 17:59 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-17 17:59 | Wave 5: 2 of 2 tasks done | workers | ✅ |
| 2026-12-17 17:59 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-17 17:59 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-17 17:59 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-17 17:59 | Verify 2 | verifier | ❌ 1 failures |
| 2026-12-17 17:59 | Stopped: checks failing. Open: pytest tests: DEBUG hscaffold.core.terminal.output.console.console:console.py:96 Printed 1 lines in plain mode. DEBUG hscaffold.core.terminal.output.mode.mode:mode.py:155 Plain output: the output is not a terminal. DEBUG hscaffold.core.terminal.output.mode.mode:mode.py:113 The out stream ha | workflow | ❌ |
| 2026-12-17 17:59 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T4.11 on feature/T4.11; /ticket-run T4.11 continues it | workflow | ⚠️ |
| 2026-12-17 18:00 | Plan change approved: K06 also owns tests/module/setup/wizard/step/management/test_step.py, which used GitLab as its tool with no adapter | 👤 person | 🟢 |
| 2026-12-17 19:06 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-17 19:06 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-17 19:06 | Verify 2 | verifier | ✅ passed |
| 2026-12-17 19:06 | Review 1 (full) | reviewer | ⚠️ 3 blocking, 7 follow-ups |
| 2026-12-17 19:06 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-17 19:06 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 6 follow-ups |
| 2026-12-17 19:06 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-17 19:22 | Code reviewed, push approved | 👤 person | 🟢 |
| 2026-12-17 19:40 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-17 19:40 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T4.11` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-17 15:57:44 |
| 🕒 Last activity | 2026-12-17 19:40:49 |
| ⏱️ **Overall ticket time** (first start to last activity) | **3h43m04s** |
| 🤖 Time with agents working (sum of runs) | 3h18m18s |
| ⏸️ Time between runs (approvals, fixes) | 24m46s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **27.03M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 39k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 116k | 2.24M | 5.26M | **7.62M** |
| 🔵 sonnet | 0k | 237k | 1.56M | 14.14M | **15.93M** |
| 🟣 opus | 0k | 105k | 712k | 2.67M | **3.48M** |
| **All models** | 0k | 460k | 4.51M | 22.07M | **27.03M** |

### 1. ticket-plan · 2026-12-17 15:57:44 to 16:09:07 · ⏱️ 11m22s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 15:57:44 | 15:58:53 | 1m08s | 3 |
| Check | 15:58:53 | 15:58:59 | 0m06s | 1 |
| Plan | 15:59:00 | 16:08:47 | 9m47s | 1 |
| Write | 16:08:47 | 16:09:07 | 0m19s | 2 |

Tokens of this run: 0k · 85k · 544k · 2.12M · **2.75M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T4.11 | 🟢 haiku | 15:57:44 | 15:57:50 | 0m05s | 0k | 0k | 32k | 35k | **68k** |
| ✅ claim T4.11 | 🟢 haiku | 15:57:50 | 15:58:03 | 0m13s | 0k | 0k | 32k | 35k | **68k** |
| ✅ ticket-writer T4.11 | 🔵 sonnet | 15:58:04 | 15:58:53 | 0m49s | 0k | 7k | 69k | 545k | **623k** |
| ✅ check TICKET.md T4.11 | 🟢 haiku | 15:58:53 | 15:58:59 | 0m06s | 0k | 0k | 33k | 35k | **69k** |
| ✅ planner T4.11 | 🟣 opus | 15:59:00 | 16:08:47 | 9m47s | 0k | 75k | 308k | 1.40M | **1.79M** |
| ✅ plan.py write T4.11 | 🟢 haiku | 16:08:47 | 16:08:52 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T4.11 | 🟢 haiku | 16:08:52 | 16:09:07 | 0m14s | 0k | 1k | 34k | 35k | **70k** |

### 2. ticket-run · 2026-12-17 16:16:22 to 17:59:26 · ⏱️ 1h43m04s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 16:16:22 | 16:16:58 | 0m36s | 4 |
| Waves | 16:16:59 | 17:35:53 | 1h18m53s | 29 |
| Verify | 17:35:53 | 17:59:15 | 23m21s | 6 |
| Review | | | not run | 0 |
| Finish | 17:59:15 | 17:59:26 | 0m11s | 1 |

Tokens of this run: 0k · 277k · 2.24M · 16.13M · **18.65M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.11 | 🟢 haiku | 16:16:22 | 16:16:49 | 0m27s | 0k | 3k | 39k | 32k | **75k** |
| ✅ outline 1/3 T4.11 | 🟢 haiku | 16:16:50 | 16:16:56 | 0m06s | 0k | 1k | 33k | 34k | **68k** |
| ✅ outline 2/3 T4.11 | 🟢 haiku | 16:16:50 | 16:16:58 | 0m08s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 3/3 T4.11 | 🟢 haiku | 16:16:50 | 16:16:57 | 0m07s | 0k | 1k | 33k | 34k | **69k** |
| ✅ K01 test-writer | 🔵 sonnet | 16:16:59 | 16:19:14 | 2m15s | 0k | 17k | 69k | 602k | **689k** |
| ✅ K02 test-writer | 🔵 sonnet | 16:16:59 | 16:21:39 | 4m39s | 0k | 7k | 46k | 178k | **231k** |
| ✅ K03 test-writer | 🔵 sonnet | 16:16:59 | 16:19:27 | 2m27s | 0k | 10k | 50k | 275k | **336k** |
| ✅ K04 test-writer | 🔵 sonnet | 16:17:00 | 16:22:16 | 5m16s | 0k | 8k | 48k | 311k | **368k** |
| ✅ K05 test-writer | 🔵 sonnet | 16:17:00 | 16:19:26 | 2m26s | 0k | 10k | 49k | 363k | **422k** |
| ✅ K06 test-writer | 🔵 sonnet | 16:17:00 | 16:19:08 | 2m07s | 0k | 8k | 59k | 533k | **602k** |
| ✅ K07 test-writer | 🔵 sonnet | 16:17:00 | 16:20:13 | 3m12s | 0k | 21k | 78k | 627k | **728k** |
| ✅ K08 test-writer | 🔵 sonnet | 16:17:01 | 16:21:49 | 4m48s | 0k | 19k | 81k | 1.09M | **1.19M** |
| ✅ K09 test-writer | 🔵 sonnet | 16:19:08 | 16:20:04 | 0m56s | 0k | 2k | 37k | 163k | **204k** |
| ✅ integrate Waves | 🟢 haiku | 16:22:16 | 16:22:26 | 0m09s | 0k | 0k | 33k | 35k | **68k** |
| ✅ K10 implementer | 🔵 sonnet | 16:22:27 | 16:24:43 | 2m15s | 0k | 8k | 61k | 254k | **324k** |
| ❌ K11 implementer | 🔵 sonnet | 16:22:27 | 16:26:35 | 4m07s | 0k | 7k | 56k | 240k | **303k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 16:27:28 | 16:27:46 | 0m17s | 0k | 1k | 34k | 160k | **196k** |
| ✅ integrate Waves | 🟢 haiku | 16:27:46 | 16:28:59 | 1m12s | 0k | 0k | 33k | 71k | **105k** |
| ✅ K11 implementer | 🔵 sonnet | 16:29:00 | 16:35:03 | 6m03s | 0k | 10k | 60k | 606k | **677k** |
| ✅ integrate Waves | 🟢 haiku | 16:35:03 | 16:41:41 | 6m37s | 0k | 0k | 62k | 5k | **69k** |
| ❌ K12 implementer | 🔵 sonnet | 16:41:41 | 16:44:27 | 2m45s | 0k | 9k | 64k | 762k | **837k** |
| ✅ K13 implementer | 🔵 sonnet | 16:41:42 | 16:43:23 | 1m41s | 0k | 9k | 65k | 373k | **447k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 16:47:04 | 16:47:18 | 0m14s | 0k | 0k | 36k | 78k | **115k** |
| ✅ integrate Waves | 🟢 haiku | 16:47:20 | 16:47:33 | 0m13s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K12 implementer | 🔵 sonnet | 16:47:34 | 16:52:55 | 5m21s | 0k | 10k | 69k | 1.01M | **1.09M** |
| ✅ integrate Waves | 🟢 haiku | 16:58:35 | 17:05:35 | 6m59s | 0k | 0k | 63k | 5k | **69k** |
| ✅ K14 implementer | 🔵 sonnet | 17:05:35 | 17:21:58 | 16m22s | 0k | 40k | 192k | 4.16M | **4.39M** |
| ✅ integrate Waves | 🟢 haiku | 17:24:39 | 17:31:07 | 6m28s | 0k | 0k | 63k | 5k | **69k** |
| ✅ K15 doc-writer | 🟢 haiku | 17:31:07 | 17:32:18 | 1m10s | 0k | 11k | 67k | 765k | **844k** |
| ✅ K17 doc-writer | 🟢 haiku | 17:31:07 | 17:33:33 | 2m25s | 0k | 14k | 99k | 1.63M | **1.75M** |
| ✅ integrate Waves | 🟢 haiku | 17:33:34 | 17:33:46 | 0m12s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K16 doc-writer | 🟢 haiku | 17:33:47 | 17:35:38 | 1m51s | 0k | 18k | 94k | 1.26M | **1.37M** |
| ✅ integrate Waves | 🟢 haiku | 17:35:38 | 17:35:53 | 0m14s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 17:35:53 | 17:47:13 | 11m19s | 0k | 1k | 68k | 4k | **75k** |
| ✅ verdict page 0 | 🟢 haiku | 17:47:13 | 17:47:35 | 0m21s | 0k | 4k | 36k | 35k | **76k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 17:47:35 | 17:47:56 | 0m20s | 0k | 1k | 41k | 165k | **208k** |
| ✅ integrate Verify | 🟢 haiku | 17:47:57 | 17:48:07 | 0m09s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 2 | 🟢 haiku | 17:48:07 | 17:58:55 | 10m48s | 0k | 1k | 68k | 4k | **75k** |
| ✅ verdict page 0 | 🟢 haiku | 17:58:56 | 17:59:15 | 0m18s | 0k | 3k | 36k | 35k | **75k** |
| ✅ events T4.11 | 🟢 haiku | 17:59:15 | 17:59:26 | 0m11s | 0k | 2k | 36k | 36k | **75k** |

### 3. ticket-run · 2026-12-17 18:01:57 to 19:07:59 · ⏱️ 1h06m02s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 18:01:57 | 18:02:37 | 0m40s | 4 |
| Waves | | | not run | 0 |
| Verify | 18:02:37 | 18:26:23 | 23m45s | 6 |
| Review | 18:26:23 | 19:06:02 | 39m39s | 6 |
| Finish | 19:06:02 | 19:07:59 | 1m57s | 5 |

Tokens of this run: 0k · 83k · 1.31M · 3.49M · **4.88M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.11 | 🟢 haiku | 18:01:57 | 18:02:27 | 0m29s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/3 T4.11 | 🟢 haiku | 18:02:27 | 18:02:37 | 0m10s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T4.11 | 🟢 haiku | 18:02:27 | 18:02:34 | 0m06s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 3/3 T4.11 | 🟢 haiku | 18:02:27 | 18:02:35 | 0m07s | 0k | 1k | 32k | 34k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 18:02:37 | 18:14:34 | 11m56s | 0k | 1k | 66k | 4k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 18:14:34 | 18:14:49 | 0m15s | 0k | 3k | 37k | 31k | **73k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 18:14:50 | 18:15:11 | 0m21s | 0k | 1k | 50k | 221k | **274k** |
| ✅ integrate Verify | 🟢 haiku | 18:15:13 | 18:15:21 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 18:15:22 | 18:26:08 | 10m46s | 0k | 0k | 60k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 18:26:09 | 18:26:23 | 0m13s | 0k | 2k | 34k | 34k | **72k** |
| ✅ reviewer round 1 | 🟣 opus | 18:26:23 | 18:29:40 | 3m17s | 0k | 22k | 297k | 1.03M | **1.35M** |
| ✅ FIX-K14+K12+K07+K08+K04+K15+K16 implementer (fix) | 🔵 sonnet | 18:29:41 | 18:31:53 | 2m11s | 0k | 9k | 72k | 851k | **933k** |
| ✅ integrate Review | 🟢 haiku | 18:34:59 | 18:44:17 | 9m17s | 0k | 0k | 64k | 2k | **68k** |
| ✅ verifier after review 1 | 🟢 haiku | 18:44:17 | 19:04:35 | 20m17s | 0k | 0k | 70k | 0k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 19:04:37 | 19:04:49 | 0m12s | 0k | 3k | 37k | 31k | **71k** |
| ✅ reviewer round 2 | 🟣 opus | 19:04:49 | 19:06:02 | 1m12s | 0k | 7k | 106k | 231k | **346k** |
| ✅ events T4.11 | 🟢 haiku | 19:06:02 | 19:06:09 | 0m06s | 0k | 1k | 33k | 34k | **68k** |
| ✅ scribe T4.11 | 🟢 haiku | 19:06:09 | 19:06:59 | 0m50s | 0k | 7k | 53k | 233k | **295k** |
| ✅ explainer T4.11 | 🔵 sonnet | 19:06:09 | 19:07:41 | 1m32s | 0k | 12k | 91k | 524k | **628k** |
| ✅ docs check T4.11 1 | 🟢 haiku | 19:07:41 | 19:07:49 | 0m08s | 0k | 0k | 32k | 34k | **66k** |
| ✅ timings T4.11 | 🟢 haiku | 19:07:51 | 19:07:59 | 0m08s | 0k | 0k | 32k | 34k | **67k** |

### 4. ticket-run · 2026-12-17 19:23:00 to 19:40:49 · ⏱️ 17m48s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 19:23:00 | 19:28:57 | 5m57s | 4 |
| Waves | | | not run | 0 |
| Verify | 19:28:57 | 19:40:05 | 11m07s | 2 |
| Review | | | not run | 0 |
| Finish | 19:40:05 | 19:40:49 | 0m43s | 5 |

Tokens of this run: 0k · 12k · 412k · 325k · **751k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.11 | 🟢 haiku | 19:23:00 | 19:28:46 | 5m46s | 0k | 3k | 70k | 2k | **77k** |
| ✅ outline 1/3 T4.11 | 🟢 haiku | 19:28:47 | 19:28:55 | 0m08s | 0k | 0k | 33k | 35k | **69k** |
| ✅ outline 2/3 T4.11 | 🟢 haiku | 19:28:47 | 19:28:57 | 0m10s | 0k | 1k | 33k | 35k | **70k** |
| ✅ outline 3/3 T4.11 | 🟢 haiku | 19:28:47 | 19:28:55 | 0m08s | 0k | 1k | 33k | 35k | **70k** |
| ✅ verifier round 1 | 🟢 haiku | 19:28:57 | 19:39:51 | 10m53s | 0k | 0k | 67k | 4k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 19:39:52 | 19:40:05 | 0m13s | 0k | 3k | 35k | 35k | **73k** |
| ✅ events T4.11 | 🟢 haiku | 19:40:05 | 19:40:11 | 0m06s | 0k | 0k | 33k | 35k | **69k** |
| ✅ docs check T4.11 1 | 🟢 haiku | 19:40:14 | 19:40:22 | 0m08s | 0k | 0k | 33k | 35k | **68k** |
| ✅ explainer T4.11 (fix links) | 🔵 sonnet | 19:40:23 | 19:40:35 | 0m11s | 0k | 0k | 33k | 40k | **74k** |
| ✅ docs check T4.11 2 | 🟢 haiku | 19:40:35 | 19:40:45 | 0m10s | 0k | 0k | 3k | 65k | **68k** |
| 🔄 integrator finish T4.11 | 🔵 sonnet | 19:40:47 | 19:40:49 | 0m01s | 0k | 0k | 35k | 0k | **35k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| docs/technical/adapters/gitlab-issues.md | Owner K15. The Columns section says the adapter's defaults follow the `status::` example of BR-F6-06. The adapter has no default mapping, and REQ-T04-05 gives the defaults Backlog, Ready, Planned, Running, In review and Done. Say that the table is an example to write in `project-management.columns`. Note too that `ProjectManagementConfig` has no `columns` field yet. In the Notes, say that no write but `assign` and `unassign` sends `assignee_ids`. |
| src/hscaffold/extension/adapter/pm/gitlab/gitlab.py tests/contract/pm/gitlab/fake/workspace.py tests/contract/pm/gitlab/item/test_assignee.py | Owner K14, with K01 and K07. `assign` (gitlab.py:766-768) logs that the issue was assigned without checking the answer. To my knowledge GitLab silently drops an assignee who cannot read the project, so the claim would look made while the returned item has no assignee. Compare the assignee of the written issue with the account, and raise SEProjectToolRefusedError when it differs. This GitLab behaviour was not checked against a live instance. |
| src/hscaffold/extension/adapter/pm/gitlab/link/link.py tests/extension/adapter/pm/gitlab/link/test_link.py | Owner K13, with K05. On an instance without epics, every parent link asks for the group epics again and logs an ERROR for a normal, handled case. Remember the first refusal for the life of the object. Also, `_closest` (line 130) accepts a link of any type: when the two issues are already linked by `is_blocked_by`, it reports `relates_to` although none exists, and the parent does not read back. |
| docs/technical/README.md | Owner K15. Step 3 of How it works still says `mkdocs.yml` lists the three adapter pages: there are four. Step 1 lists the adapter code folders without `.../pm/gitlab/`. |
| tests/contract/README.md | Owner K17. The heading `### The headless suite` now appears twice in a row, after item 27. Remove the added one. |
| src/hscaffold/extension/README.md src/hscaffold/README.md | No owner in this plan: T5.28 holds both files. extension/README.md still says seven project-management adapters are registered, with GitLab still to come, and its table leaves out `gitlab`. The plan says src/hscaffold/README.md has the same gap. Correct both in T5.28 or right after it merges. T5.28 also changes `src/hscaffold/.graphify/graph.svg` and `src/hscaffold/extension/.graphify/graph.svg`: whichever ticket merges second redraws them. |
| docs/tickets/T4.11/PROGRESS.md | The recorded evidence is one local run. `ci.yml` runs a pull request on Linux only, and Windows and macOS at night or with the label `full-matrix`. Put that label on this pull request, so that criterion 1 is shown on the three systems before the merge. |
| src/hscaffold/extension/adapter/pm/gitlab/gitlab.py | Owner K14. In `update_item` (gitlab.py:520-522), `item.roadmap_id` is a required `str`, so `or current is None` can never be true: remove it. Add a `Raises:` entry for SEProjectToolRefusedError (an issue with no roadmap ID, or a filed one), as `read_item` and `close_item` have. |
| tests/contract/pm/gitlab/item/test_item.py | Owner K07. `test_updating_a_filed_issue_is_refused_and_sends_no_put` (line 207) files an issue titled `Crash`, which has no roadmap ID, so it would be refused even without the fingerprint check. File it with a title that opens with a roadmap ID, as the test at line 290 does, so that only the marker causes the refusal. |
| tests/extension/adapter/pm/gitlab/board/test_board.py | Owner K04. `_stop_after_first_list` (line 84) never uses its `stand_in` and `mapping` parameters: remove them. It builds the half-made board by hand. A stand-in that fails on the second `POST /lists` would also test the real failure path of `ensure`. |
| src/hscaffold/extension/adapter/pm/gitlab/README.md | Owner K16. Complete the operations table: `ensure_project` also reads `GET /labels` and creates the missing labels; `update_item` also reads the links of the issue and creates the missing labels; `close_item` also reads `GET /boards` when a mapping is set; `move_item` reads `GET /boards` before the issue. Line 101 says the reader takes the column from the `status::` label, but it takes it from the mapped label, whatever its name. Wrap lines 74 and 104 at 120 characters. |
| docs/technical/adapters/gitlab-issues.md | Owner K15. The row `Column of a state` says a list is the label of its `status::` state. Say it is the mapped column, whatever its name, as the README now does. |
| src/hscaffold/README.md src/hscaffold/extension/README.md | According to the plan's assumptions, both pages still say this adapter is to come, and the open ticket T5.28 holds them. T5.28, or a later change, corrects that sentence once T4.11 is merged. |
