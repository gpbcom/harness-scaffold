# 🎫 T9.36: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-09](../../specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md)
- [📌 REQ-T13-11](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md)
- [📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)
- [📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md)
- [📜 D40](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md)
- [📜 D60](../../specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📜 D49](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)
- [📜 D17](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📏 BR-F11-04](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [⚙️ T13 AI tool settings and hooks](../../specs/03-technical/t13-ai-tool-settings-and-hooks/README.md)
- [Security](../../specs/05-non-functional/security.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Maintainability](../../specs/05-non-functional/maintainability.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-29 12:39 | Plan written: 18 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-29 12:41 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-29 13:06 | No task owned tests/packaging/marketplace/wheel/installer/stand_in_installer.py: given to K03 | test-writer | ➕ added |
| 2026-12-29 14:16 | Integrate (Waves): hand-off of K03 refused as a whole, out of its scope: tests/packaging/marketplace/wheel/installer/stand_in_installer.py | ticket_tree.py | ⛔ |
| 2026-12-29 14:16 | Integrate (Waves) | runner | ✅ 7 integrated, 1 blocked, not committed |
| 2026-12-29 14:16 | Wave 1: tests/packaging/marketplace/wheel/installer/stand_in_installer.py blocked K03 and no task owned it: given to K03, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-29 14:16 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-29 14:16 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-29 14:16 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-29 14:16 | Wave 2: 5 of 5 tasks done | workers | ✅ |
| 2026-12-29 14:16 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-29 14:16 | Wave 3: 3 of 3 tasks done | workers | ✅ |
| 2026-12-29 14:16 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-29 14:16 | Wave 5: 0 of 1 tasks done | workers | ❌ |
| 2026-12-29 14:16 | Stopped in wave 5: K16 not done | workflow | ❌ |
| 2026-12-29 16:15 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-29 16:15 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-29 16:15 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-29 16:15 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-29 16:15 | Verify: 1 problem(s) reported by finished tasks sent to their owners: tests/packaging/marketplace/wheel/test_wheel.py | workers | 🔁 |
| 2026-12-29 16:15 | Verify: 1 blocking file(s) sent to their owners: tests/packaging/marketplace/test_check.py | workers | 🔁 |
| 2026-12-29 16:15 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-29 16:15 | Verify 2 | verifier | ✅ passed |
| 2026-12-29 16:15 | Review 1 (full) | reviewer | ✅ 0 blocking, 6 follow-ups |
| 2026-12-29 16:15 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-29 16:52 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-29 16:52 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| tests/packaging/marketplace/test_parity.py | Line 312 and line 327: the test gives `hscaffold init --config` an answers file outside the project and asserts it stays outside. But step 6 of setup.md.template copies the approved answers to the project's own `harness.yaml` and passes that path, because the real `init --config` refuses any other file (`SESetupReplayConfigElsewhereError`). The stand-in hscaffold accepts both, so the test passes on a path the real engine refuses. Make the init case write the answers to `<project>/harness.yaml` after the approval and assert `--config <project>/harness.yaml`. Keep the 'outside the project' check for the temporary file of step 5 only. Owner: K06. |
| packaging/marketplaces/setup.md.template | `hscaffold init --config` replays and asks nothing, so it prints no preview. Step 6 has the agent write its own preview of 'what the command will write', which is not the terminal's UC-F1-06 summary. Until the engine has a read-only preview for the replay, record this as an assumption. Step 5 says `<answers>` is the file outside the project, and step 6 then redefines it as the project's `harness.yaml`: use one name for each. Owner: K12. |
| packaging/marketplaces/README.md packaging/marketplaces/plugin.py | How it works step 6 ('The bundle holds no hook, no program and no command skill') and the MarketplacePlugin docstring both say the bundle holds no program, but it ships `skills/hscaffold-install/scripts/wheel.py`. Write 'no top-level `bin/` folder', as the Overview does. Also: the Overview says Codex reads 'its own catalogue' (its layout has none: it reads the shared `.claude-plugin/marketplace.json`); How it works step 3 says a skill 'whose front matter names no skill' stops the build (the code refuses a front matter that is missing or names another skill); step 9 says a project already set up goes to 'its own status command' (it is `hscaffold doctor`). Owner: K16. |
| packaging/marketplaces/plugin.py | `write()` hard-codes `plugin / "skills" / INSTALL_SKILL / "scripts"` instead of using each layout's `skills` folder. That is harmless today, since both layouts say `skills`, but it will drift if a layout changes. Owner: K14. |
| packaging/marketplaces/wheel.py | `SCHEMES` accepts `http://`, as the plan pins. The SHA-256 still guards the wheel, and the builder only writes https URLs. Accepting `https://` alone would close a downgrade with no cost. This needs a plan change, so it is left to a later ticket. |
| docs/tickets/T9.36/PROGRESS.md | The Events table ends at 'Stopped in wave 5: K16 not done', yet K16's README work is in the ticket's diff. Record K16's completion, or the run that integrated it, so the log matches the tree. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.36` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-29 12:07:53 |
| 🕒 Last activity | 2026-12-29 16:52:21 |
| ⏱️ **Overall ticket time** (first start to last activity) | **4h44m28s** |
| 🤖 Time with agents working (sum of runs) | 3h52m49s |
| ⏸️ Time between runs (approvals, fixes) | 51m39s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **24.13M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 33k · 40k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 105k | 1.54M | 3.86M | **5.50M** |
| 🔵 sonnet | 0k | 222k | 1.99M | 9.96M | **12.17M** |
| 🟣 opus | 0k | 117k | 329k | 6.02M | **6.47M** |
| **All models** | 0k | 444k | 3.85M | 19.83M | **24.13M** |

### 1. ticket-plan · 2026-12-29 12:07:53 to 12:39:19 · ⏱️ 31m26s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 12:07:53 | 12:13:06 | 5m13s | 3 |
| Check | 12:13:06 | 12:14:03 | 0m57s | 1 |
| Plan | 12:14:08 | 12:28:17 | 14m09s | 1 |
| Write | 12:28:17 | 12:39:19 | 11m01s | 2 |

Tokens of this run: 0k · 114k · 446k · 2.87M · **3.44M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.36 | 🟢 haiku | 12:07:53 | 12:09:00 | 1m07s | 0k | 0k | 31k | 33k | **65k** |
| ✅ claim T9.36 | 🟢 haiku | 12:09:01 | 12:11:00 | 1m58s | 0k | 0k | 31k | 33k | **65k** |
| ✅ ticket-writer T9.36 | 🔵 sonnet | 12:11:06 | 12:13:06 | 1m59s | 0k | 12k | 141k | 693k | **848k** |
| ✅ check TICKET.md T9.36 | 🟢 haiku | 12:13:06 | 12:14:03 | 0m57s | 0k | 0k | 31k | 33k | **66k** |
| ✅ planner T9.36 | 🟣 opus | 12:14:08 | 12:28:17 | 14m09s | 0k | 98k | 145k | 2.01M | **2.25M** |
| ✅ plan.py write T9.36 | 🟢 haiku | 12:28:17 | 12:33:28 | 5m10s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md T9.36 | 🟢 haiku | 12:33:29 | 12:39:19 | 5m49s | 0k | 1k | 33k | 34k | **69k** |

### 2. ticket-run · 2026-12-29 12:42:21 to 14:16:28 · ⏱️ 1h34m06s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:42:21 | 12:48:42 | 6m20s | 2 |
| Waves | 12:48:43 | 14:16:28 | 1h27m45s | 26 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 224k · 1.85M · 8.76M · **10.83M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.36 | 🟢 haiku | 12:42:21 | 12:47:46 | 5m24s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/1 T9.36 | 🟢 haiku | 12:47:46 | 12:48:42 | 0m55s | 0k | 3k | 33k | 34k | **71k** |
| ✅ K01 test-writer | 🔵 sonnet | 12:48:43 | 12:56:41 | 7m58s | 0k | 6k | 51k | 190k | **248k** |
| ✅ K02 test-writer | 🔵 sonnet | 12:48:43 | 12:53:44 | 5m01s | 0k | 5k | 44k | 170k | **220k** |
| ✅ K03 test-writer | 🔵 sonnet | 12:48:44 | 12:59:42 | 10m58s | 0k | 19k | 68k | 372k | **459k** |
| ✅ K04 test-writer | 🔵 sonnet | 12:48:44 | 12:52:53 | 4m08s | 0k | 15k | 91k | 441k | **549k** |
| ✅ K05 test-writer | 🔵 sonnet | 12:48:45 | 12:53:13 | 4m28s | 0k | 19k | 82k | 561k | **663k** |
| ✅ K06 test-writer | 🔵 sonnet | 12:48:46 | 12:51:22 | 2m36s | 0k | 9k | 68k | 325k | **402k** |
| ✅ K07 test-writer | 🔵 sonnet | 12:48:46 | 12:53:17 | 4m30s | 0k | 9k | 74k | 313k | **397k** |
| ✅ K08 test-writer | 🔵 sonnet | 12:48:47 | 12:54:51 | 6m04s | 0k | 3k | 41k | 123k | **168k** |
| ✅ integrate Waves | 🟢 haiku | 12:59:45 | 13:06:39 | 6m53s | 0k | 0k | 32k | 34k | **67k** |
| ✅ adopt Wave 1 | 🟢 haiku | 13:06:39 | 13:06:47 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K03 test-writer | 🔵 sonnet | 13:06:49 | 13:15:27 | 8m38s | 0k | 15k | 61k | 248k | **325k** |
| ✅ integrate Waves | 🟢 haiku | 13:15:30 | 13:16:47 | 1m16s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K09 implementer | 🔵 sonnet | 13:16:47 | 13:52:25 | 35m37s | 0k | 10k | 162k | 596k | **769k** |
| ✅ K10 implementer | 🔵 sonnet | 13:16:48 | 13:28:03 | 11m15s | 0k | 7k | 54k | 343k | **405k** |
| ✅ K11 implementer | 🔵 sonnet | 13:16:49 | 13:19:36 | 2m47s | 0k | 9k | 66k | 337k | **412k** |
| ✅ K12 implementer | 🔵 sonnet | 13:16:50 | 13:20:28 | 3m38s | 0k | 11k | 101k | 804k | **917k** |
| ✅ K13 implementer | 🔵 sonnet | 13:16:50 | 13:33:22 | 16m31s | 0k | 3k | 82k | 366k | **452k** |
| ✅ integrate Waves | 🟢 haiku | 13:52:25 | 13:52:37 | 0m12s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K14 implementer | 🔵 sonnet | 13:52:38 | 14:08:47 | 16m08s | 0k | 14k | 173k | 790k | **978k** |
| ✅ K17 doc-writer | 🟢 haiku | 13:52:39 | 13:53:28 | 0m48s | 0k | 8k | 57k | 546k | **612k** |
| ✅ K18 doc-writer | 🟢 haiku | 13:52:40 | 13:53:05 | 0m24s | 0k | 3k | 42k | 251k | **297k** |
| ✅ integrate Waves | 🟢 haiku | 14:08:49 | 14:09:00 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K15 implementer | 🔵 sonnet | 14:09:02 | 14:14:05 | 5m02s | 0k | 13k | 102k | 528k | **644k** |
| ✅ integrate Waves | 🟢 haiku | 14:14:07 | 14:14:14 | 0m06s | 0k | 0k | 35k | 31k | **67k** |
| ❌ K16 doc-writer | 🟢 haiku | 14:14:15 | 14:15:22 | 1m07s | 0k | 13k | 63k | 674k | **751k** |
| ❌ K16 doc-writer | 🟢 haiku | 14:15:23 | 14:16:19 | 0m55s | 0k | 12k | 57k | 460k | **530k** |
| ✅ events T9.36 | 🟢 haiku | 14:16:20 | 14:16:28 | 0m08s | 0k | 1k | 34k | 35k | **71k** |

### 3. ticket-run · 2026-12-29 15:02:59 to 16:17:28 · ⏱️ 1h14m29s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:02:59 | 15:03:41 | 0m42s | 2 |
| Waves | 15:03:42 | 15:04:51 | 1m09s | 2 |
| Verify | 15:04:52 | 16:10:48 | 1h05m56s | 12 |
| Review | 16:10:49 | 16:14:58 | 4m09s | 1 |
| Finish | 16:14:58 | 16:17:28 | 2m29s | 5 |

Tokens of this run: 0k · 94k · 1.25M · 7.91M · **9.26M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.36 | 🟢 haiku | 15:02:59 | 15:03:29 | 0m30s | 0k | 3k | 36k | 35k | **76k** |
| ✅ outline 1/1 T9.36 | 🟢 haiku | 15:03:29 | 15:03:41 | 0m11s | 0k | 3k | 34k | 34k | **72k** |
| ✅ K16 doc-writer | 🟢 haiku | 15:03:42 | 15:04:44 | 1m01s | 0k | 13k | 70k | 609k | **693k** |
| ✅ integrate Waves | 🟢 haiku | 15:04:45 | 15:04:51 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 15:04:52 | 15:26:35 | 21m42s | 0k | 1k | 62k | 9k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 15:26:35 | 15:26:50 | 0m14s | 0k | 4k | 35k | 34k | **74k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 15:26:51 | 15:28:23 | 1m32s | 0k | 2k | 58k | 135k | **196k** |
| ❌ K03 test-writer (fix) | 🔵 sonnet | 15:26:52 | 15:36:53 | 10m01s | 0k | 4k | 61k | 354k | **420k** |
| ✅ integrate Verify | 🟢 haiku | 15:36:53 | 15:36:58 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 15:37:00 | 15:48:32 | 11m31s | 0k | 1k | 50k | 195k | **247k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 15:37:01 | 15:47:48 | 10m46s | 0k | 2k | 45k | 230k | **278k** |
| ✅ integrate Verify | 🟢 haiku | 15:48:32 | 15:48:39 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 15:48:41 | 15:49:53 | 1m12s | 0k | 2k | 57k | 306k | **367k** |
| ✅ integrate Verify | 🟢 haiku | 15:49:54 | 15:50:00 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 15:50:00 | 16:10:37 | 20m36s | 0k | 0k | 61k | 9k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 16:10:39 | 16:10:48 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 16:10:49 | 16:14:58 | 4m09s | 0k | 19k | 183k | 4.01M | **4.21M** |
| ✅ events T9.36 | 🟢 haiku | 16:14:58 | 16:15:06 | 0m07s | 0k | 1k | 33k | 35k | **70k** |
| ✅ scribe T9.36 | 🟢 haiku | 16:15:06 | 16:15:35 | 0m28s | 0k | 6k | 53k | 180k | **241k** |
| ✅ explainer T9.36 | 🔵 sonnet | 16:15:06 | 16:17:17 | 2m11s | 0k | 20k | 176k | 1.49M | **1.68M** |
| ✅ docs check T9.36 1 | 🟢 haiku | 16:17:17 | 16:17:21 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T9.36 | 🟢 haiku | 16:17:23 | 16:17:28 | 0m04s | 0k | 0k | 32k | 34k | **67k** |

### 4. ticket-run · 2026-12-29 16:19:34 to 16:52:21 · ⏱️ 32m47s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 16:19:34 | 16:20:15 | 0m40s | 2 |
| Waves | | | not run | 0 |
| Verify | 16:20:15 | 16:51:54 | 31m39s | 2 |
| Review | | | not run | 0 |
| Finish | 16:51:55 | 16:52:21 | 0m26s | 5 |

Tokens of this run: 0k · 11k · 304k · 288k · **605k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.36 | 🟢 haiku | 16:19:34 | 16:20:03 | 0m29s | 0k | 3k | 36k | 35k | **76k** |
| ✅ outline 1/1 T9.36 | 🟢 haiku | 16:20:04 | 16:20:15 | 0m11s | 0k | 3k | 34k | 34k | **72k** |
| ✅ verifier round 1 | 🟢 haiku | 16:20:15 | 16:51:44 | 31m28s | 0k | 0k | 63k | 9k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 16:51:45 | 16:51:54 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ events T9.36 | 🟢 haiku | 16:51:55 | 16:52:03 | 0m08s | 0k | 0k | 32k | 34k | **68k** |
| ✅ docs check T9.36 1 | 🟢 haiku | 16:52:05 | 16:52:09 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| ✅ explainer T9.36 (fix links) | 🔵 sonnet | 16:52:10 | 16:52:14 | 0m04s | 0k | 0k | 32k | 39k | **72k** |
| ✅ docs check T9.36 2 | 🟢 haiku | 16:52:14 | 16:52:19 | 0m04s | 0k | 0k | 3k | 63k | **67k** |
| 🔄 integrator finish T9.36 | 🔵 sonnet | 16:52:19 | 16:52:21 | 0m01s | 0k | 0k | 35k | 0k | **35k** |
<!-- /timings -->
