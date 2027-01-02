# 🎫 T9.83: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)
- [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)
- [📌 REQ-T05-16](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)
- [📌 REQ-T13-08](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)
- [📏 BR-F2-02: Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- [📏 BR-F2-04: A rule with no enforcer is listed as unenforced](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
- [📏 BR-F2-05: The same rule from several sources is one rule with all its sources](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)
- [🗃️ E-F2-01: Extracted rule](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)
- [🗃️ E-F2-02: Rule source](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)
- [📌 REQ-T13-09: Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [📜 D70: Every stage works whatever the harness and the AI tool](../../specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)
- [AI coding tool interface](../../technical/interfaces/ai-tool.md)
- [Architecture](../../technical/architecture.md#the-six-layers)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Privacy](../../specs/05-non-functional/privacy.md#measure)
- [Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
|------|-------|----|--------|
| 2027-01-02 07:37 | Plan written: 19 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2027-01-02 12:40 | 📝 Plan change: K13 done-when no longer runs tests/contract/ai/antigravity, which does not exist and no task creates | 👤 person | 🟢 |
| 2027-01-02 12:40 | Start held: T9.83 has a live ticket-run: wait for it, never start it twice. A run stopped by hand is recorded with progress.py stop --run <run id>. | start rule | ⛔ |
| 2027-01-02 13:51 | No task owned src/hscaffold/model/module/adoption/rule/secret/secret.py: given to K16 | implementer | ➕ added |
| 2027-01-02 14:11 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2027-01-02 14:11 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2027-01-02 14:11 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2027-01-02 14:11 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2027-01-02 14:11 | Wave 3: 1 blocking file(s) sent to their owners: src/hscaffold/core/instruction/setting/setting.py | workers | 🔁 |
| 2027-01-02 14:11 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2027-01-02 14:11 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2027-01-02 14:11 | Wave 3: 5 of 5 tasks done | workers | ✅ |
| 2027-01-02 14:11 | Wave 4: src/hscaffold/model/module/adoption/rule/secret/secret.py blocked K16 and no task owned it: given to K16, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2027-01-02 14:11 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2027-01-02 14:11 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2027-01-02 14:11 | Stopped before wave 5: a brief waits for a ticket already done | workflow | ⛔ |
| 2027-01-02 14:16 | 📝 Plan change: K19 brief reworded, T9.80 is merged (TKT-11) | 👤 person | 🟢 |
| 2027-01-02 15:42 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2027-01-02 15:42 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2027-01-02 15:42 | Verify 1 | verifier | ❌ 1 failures |
| 2027-01-02 15:42 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2027-01-02 15:42 | Verify 2 (selected mode) (1 not applicable) | verifier | ✅ passed |
| 2027-01-02 15:42 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 6 follow-ups |
| 2027-01-02 15:42 | Integrate (Review) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2027-01-02 15:42 | Review fix 1: 2 README(s) the fixes changed pass readmes.py check | runner | ✅ |
| 2027-01-02 15:42 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2027-01-02 15:42 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2027-01-02 15:58 | Push approved after the code review | 👤 person | 🟢 |
| 2027-01-02 15:58 | Verify 1 (push mode) | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.83` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2027-01-02 07:23:02 |
| 🕒 Last activity | 2027-01-02 15:58:53 |
| ⏱️ **Overall ticket time** (first start to last activity) | **8h35m51s** |
| 🤖 Time with agents working (sum of runs) | 3h17m55s |
| ⏸️ Time between runs (approvals, fixes) | 5h17m55s |
| 🔁 Workflow runs | 5 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **24.05M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 37k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 115k | 1.97M | 4.79M | **6.88M** |
| 🔵 sonnet | 0k | 182k | 1.70M | 8.54M | **10.42M** |
| 🟣 opus | 0k | 110k | 381k | 6.27M | **6.76M** |
| **All models** | 0k | 408k | 4.04M | 19.60M | **24.05M** |

### 1. ticket-plan · 2027-01-02 07:23:02 to 07:37:30 · ⏱️ 14m28s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 07:23:02 | 07:25:18 | 2m16s | 3 |
| Check | 07:25:18 | 07:25:36 | 0m17s | 1 |
| Plan | 07:25:37 | 07:37:09 | 11m31s | 1 |
| Write | 07:37:09 | 07:37:30 | 0m21s | 2 |

Tokens of this run: 0k · 101k · 512k · 4.61M · **5.22M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.83 | 🟢 haiku | 07:23:02 | 07:23:09 | 0m06s | 0k | 0k | 32k | 34k | **66k** |
| ✅ claim T9.83 | 🟢 haiku | 07:23:09 | 07:23:13 | 0m04s | 0k | 0k | 32k | 34k | **66k** |
| ✅ ticket-writer T9.83 | 🔵 sonnet | 07:23:14 | 07:25:18 | 2m04s | 0k | 13k | 158k | 945k | **1.12M** |
| ✅ check TICKET.md T9.83 | 🟢 haiku | 07:25:18 | 07:25:36 | 0m17s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T9.83 | 🟣 opus | 07:25:37 | 07:37:09 | 11m31s | 0k | 84k | 191k | 3.49M | **3.77M** |
| ✅ plan.py write T9.83 | 🟢 haiku | 07:37:09 | 07:37:12 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T9.83 | 🟢 haiku | 07:37:12 | 07:37:30 | 0m17s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2027-01-02 12:40:04 to 12:40:23 · ⏱️ 0m18s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:40:04 | 12:40:23 | 0m18s | 1 |
| Waves | | | not run | 0 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 3k · 36k · 35k · **75k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.83 | 🟢 haiku | 12:40:04 | 12:40:23 | 0m18s | 0k | 3k | 36k | 35k | **75k** |

### 3. ticket-run · 2027-01-02 12:44:25 to 14:11:50 · ⏱️ 1h27m25s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:44:25 | 12:45:16 | 0m50s | 2 |
| Waves | 12:45:16 | 14:11:50 | 1h26m34s | 31 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 195k · 1.99M · 9.24M · **11.43M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.83 | 🟢 haiku | 12:44:25 | 12:45:02 | 0m36s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/1 T9.83 | 🟢 haiku | 12:45:02 | 12:45:16 | 0m13s | 0k | 4k | 35k | 34k | **73k** |
| ✅ K01 test-writer | 🔵 sonnet | 12:45:16 | 12:53:43 | 8m26s | 0k | 15k | 61k | 253k | **329k** |
| ✅ K02 test-writer | 🔵 sonnet | 12:45:17 | 12:48:48 | 3m30s | 0k | 6k | 49k | 179k | **236k** |
| ✅ K03 test-writer | 🔵 sonnet | 12:45:18 | 12:49:21 | 4m02s | 0k | 10k | 64k | 256k | **331k** |
| ✅ K04 test-writer | 🔵 sonnet | 12:45:19 | 12:51:30 | 6m11s | 0k | 9k | 79k | 498k | **587k** |
| ✅ K05 test-writer | 🔵 sonnet | 12:45:20 | 12:49:28 | 4m08s | 0k | 9k | 70k | 395k | **474k** |
| ✅ K06 test-writer | 🔵 sonnet | 12:45:20 | 12:46:13 | 0m52s | 0k | 6k | 68k | 249k | **324k** |
| ✅ K07 test-writer | 🔵 sonnet | 12:45:21 | 12:53:42 | 8m20s | 0k | 21k | 132k | 908k | **1.06M** |
| ✅ K08 test-writer | 🔵 sonnet | 12:45:22 | 12:46:50 | 1m27s | 0k | 4k | 52k | 177k | **233k** |
| ✅ integrate Waves | 🟢 haiku | 12:53:43 | 12:54:00 | 0m17s | 0k | 0k | 32k | 35k | **68k** |
| ✅ stale waits wave 2 | 🟢 haiku | 12:54:01 | 12:54:04 | 0m03s | 0k | 0k | 32k | 35k | **68k** |
| ✅ K09 implementer | 🔵 sonnet | 12:54:06 | 13:01:54 | 7m47s | 0k | 2k | 42k | 125k | **170k** |
| ✅ K10 implementer | 🔵 sonnet | 12:54:07 | 13:04:49 | 10m41s | 0k | 11k | 65k | 320k | **396k** |
| ✅ K11 implementer | 🔵 sonnet | 12:54:08 | 13:07:25 | 13m17s | 0k | 4k | 46k | 178k | **229k** |
| ✅ integrate Waves | 🟢 haiku | 13:07:25 | 13:07:35 | 0m09s | 0k | 0k | 35k | 32k | **68k** |
| ✅ stale waits wave 3 | 🟢 haiku | 13:07:35 | 13:07:39 | 0m03s | 0k | 0k | 32k | 35k | **68k** |
| ❌ K12 implementer | 🔵 sonnet | 13:07:40 | 13:21:31 | 13m50s | 0k | 5k | 64k | 259k | **329k** |
| ✅ K13 implementer | 🔵 sonnet | 13:07:41 | 13:18:08 | 10m26s | 0k | 5k | 70k | 399k | **475k** |
| ✅ K14 implementer | 🔵 sonnet | 13:07:42 | 13:20:25 | 12m43s | 0k | 6k | 73k | 472k | **552k** |
| ✅ K15 implementer | 🔵 sonnet | 13:07:43 | 13:21:43 | 14m00s | 0k | 5k | 54k | 304k | **364k** |
| ✅ K17 doc-writer | 🟢 haiku | 13:07:43 | 13:08:34 | 0m50s | 0k | 10k | 79k | 503k | **592k** |
| ✅ K10 implementer (fix) | 🔵 sonnet | 13:21:44 | 13:27:34 | 5m49s | 0k | 4k | 50k | 280k | **335k** |
| ✅ integrate Waves | 🟢 haiku | 13:27:34 | 13:27:39 | 0m05s | 0k | 0k | 35k | 32k | **68k** |
| ✅ K12 implementer | 🔵 sonnet | 13:27:40 | 13:37:39 | 9m58s | 0k | 3k | 60k | 357k | **421k** |
| ✅ integrate Waves | 🟢 haiku | 13:37:39 | 13:37:54 | 0m14s | 0k | 0k | 35k | 32k | **68k** |
| ✅ stale waits wave 4 | 🟢 haiku | 13:37:54 | 13:37:58 | 0m03s | 0k | 0k | 32k | 35k | **68k** |
| ❌ K16 implementer | 🔵 sonnet | 13:37:59 | 13:51:32 | 13m32s | 0k | 7k | 82k | 678k | **769k** |
| ✅ K18 doc-writer | 🟢 haiku | 13:38:00 | 13:39:58 | 1m57s | 0k | 22k | 102k | 1.64M | **1.77M** |
| ✅ blocker claims Wave 4 | 🟢 haiku | 13:51:32 | 13:51:37 | 0m05s | 0k | 1k | 37k | 32k | **70k** |
| ✅ adopt Wave 4 | 🟢 haiku | 13:51:38 | 13:51:52 | 0m14s | 0k | 0k | 32k | 35k | **68k** |
| ✅ K16 implementer | 🔵 sonnet | 13:51:54 | 14:11:30 | 19m36s | 0k | 6k | 134k | 324k | **465k** |
| ✅ integrate Waves | 🟢 haiku | 14:11:30 | 14:11:36 | 0m06s | 0k | 0k | 32k | 35k | **68k** |
| ✅ stale waits wave 5 | 🟢 haiku | 14:11:37 | 14:11:43 | 0m05s | 0k | 0k | 32k | 35k | **68k** |
| ✅ events T9.83 | 🟢 haiku | 14:11:43 | 14:11:50 | 0m07s | 0k | 1k | 34k | 35k | **72k** |

### 4. ticket-run · 2027-01-02 14:16:23 to 15:44:19 · ⏱️ 1h27m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:16:23 | 14:17:07 | 0m44s | 2 |
| Waves | 14:17:08 | 14:17:59 | 0m50s | 2 |
| Verify | 14:18:00 | 15:02:55 | 44m54s | 6 |
| Review | 15:02:55 | 15:42:03 | 39m07s | 9 |
| Finish | 15:42:03 | 15:44:19 | 2m15s | 5 |

Tokens of this run: 0k · 96k · 1.23M · 5.53M · **6.85M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.83 | 🟢 haiku | 14:16:23 | 14:16:53 | 0m29s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/1 T9.83 | 🟢 haiku | 14:16:53 | 14:17:07 | 0m13s | 0k | 4k | 35k | 35k | **75k** |
| ✅ K19 doc-writer | 🟢 haiku | 14:17:08 | 14:17:54 | 0m45s | 0k | 8k | 55k | 464k | **528k** |
| ✅ integrate Waves | 🟢 haiku | 14:17:54 | 14:17:59 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 14:18:00 | 14:57:03 | 39m03s | 0k | 1k | 67k | 5k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 14:57:04 | 14:57:19 | 0m15s | 0k | 4k | 36k | 35k | **75k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 14:57:20 | 14:57:41 | 0m20s | 0k | 1k | 45k | 132k | **179k** |
| ✅ integrate Verify | 🟢 haiku | 14:57:43 | 14:57:49 | 0m05s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier round 2 | 🟢 haiku | 14:57:49 | 15:02:46 | 4m56s | 0k | 0k | 32k | 39k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 15:02:46 | 15:02:55 | 0m08s | 0k | 2k | 34k | 35k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 15:02:55 | 15:06:53 | 3m58s | 0k | 22k | 142k | 2.60M | **2.77M** |
| ✅ K17 doc-writer (fix) | 🟢 haiku | 15:06:54 | 15:07:31 | 0m37s | 0k | 5k | 55k | 338k | **398k** |
| ✅ K19 doc-writer (fix) | 🟢 haiku | 15:06:55 | 15:07:19 | 0m23s | 0k | 2k | 101k | 292k | **396k** |
| ✅ integrate Review | 🟢 haiku | 15:07:32 | 15:07:38 | 0m06s | 0k | 0k | 32k | 35k | **68k** |
| ✅ READMEs of review fix 1 | 🟢 haiku | 15:07:39 | 15:07:48 | 0m09s | 0k | 2k | 34k | 35k | **72k** |
| ✅ readmes.py check after review fix 1 | 🟢 haiku | 15:07:48 | 15:07:52 | 0m03s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier after review 1 | 🟢 haiku | 15:07:53 | 15:41:15 | 33m22s | 0k | 0k | 62k | 10k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 15:41:16 | 15:41:28 | 0m12s | 0k | 3k | 35k | 35k | **73k** |
| ✅ reviewer round 2 | 🟣 opus | 15:41:28 | 15:42:03 | 0m34s | 0k | 3k | 46k | 173k | **223k** |
| ✅ events T9.83 | 🟢 haiku | 15:42:03 | 15:42:09 | 0m06s | 0k | 1k | 34k | 35k | **70k** |
| ✅ scribe T9.83 | 🟢 haiku | 15:42:09 | 15:42:28 | 0m18s | 0k | 4k | 46k | 167k | **217k** |
| ✅ explainer T9.83 | 🔵 sonnet | 15:42:09 | 15:44:10 | 2m00s | 0k | 20k | 132k | 842k | **995k** |
| ✅ docs check T9.83 1 | 🟢 haiku | 15:44:10 | 15:44:14 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| ✅ timings T9.83 | 🟢 haiku | 15:44:14 | 15:44:19 | 0m04s | 0k | 0k | 32k | 35k | **68k** |

### 5. ticket-run · 2027-01-02 15:51:05 to 15:58:53 · ⏱️ 7m48s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:51:05 | 15:51:52 | 0m46s | 2 |
| Waves | | | not run | 0 |
| Verify | 15:51:52 | 15:58:35 | 6m42s | 2 |
| Review | | | not run | 0 |
| Finish | 15:58:35 | 15:58:53 | 0m18s | 3 |

Tokens of this run: 0k · 11k · 279k · 183k · **475k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.83 | 🟢 haiku | 15:51:05 | 15:51:38 | 0m32s | 0k | 3k | 37k | 36k | **77k** |
| ✅ outline 1/1 T9.83 | 🟢 haiku | 15:51:38 | 15:51:52 | 0m14s | 0k | 4k | 36k | 35k | **76k** |
| ✅ verifier round 1 | 🟢 haiku | 15:51:52 | 15:58:25 | 6m33s | 0k | 0k | 68k | 5k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 15:58:27 | 15:58:35 | 0m08s | 0k | 1k | 34k | 35k | **71k** |
| ✅ events T9.83 | 🟢 haiku | 15:58:35 | 15:58:45 | 0m10s | 0k | 0k | 33k | 35k | **69k** |
| ✅ docs check T9.83 1 | 🟢 haiku | 15:58:47 | 15:58:51 | 0m04s | 0k | 0k | 33k | 35k | **69k** |
| 🔄 integrator finish T9.83 | 🔵 sonnet | 15:58:51 | 15:58:53 | 0m02s | 0k | 0k | 36k | 0k | **36k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/core/instruction/setting/setting.py src/hscaffold/module/adoption/instruction/rule/rule.py tests/module/adoption/instruction/extraction/test_setting.py | Every rule read from a settings or hook file gets a `RuleSource` of kind `ai-instruction` and no `setting` key path. E-F2-02 lets a source name its setting key path (for example `permissions.deny`). Carrying the key path, and the `hook` kind where it applies, would let the review stage show where a denial comes from. No acceptance criterion asks for this. |
| src/hscaffold/module/adoption/scan/tool/tool.py tests/module/adoption/scan/tool/test_tool.py tests/module/adoption/scan/tool/test_setting.py | For Claude Code, the scan now lists `.claude/settings.json` twice: once inside the `.claude/` folder finding (file_count 2 in test_tool.py) and once on its own line. Drop from the settings files any file already covered by a folder finding of the same tool, or leave it out of the folder count, so that the file counts add up. |
| tests/model/module/adoption/rule/secret/test_secret.py | `SecretText.KEY_PREFIXES` (`sk-`) and the new long-key branch of `holds_secret` are tested only through the extraction test. Add unit cases in the mirror test of `SecretText`: a long `sk-` key with a digit is a secret, and a short `sk-` word or one without a digit is not. |
| docs/technical/interfaces/ai-tool.md | '`enforcement.json`, which the reader reads to link each rule' is not accurate. The reader only names the file (`ENFORCER_INDEX_NAMES`). `InstructionDocument` reads it, and `EnforcerIndex` links it. Reword. |
| src/hscaffold/model/module/adoption/instruction/gap/enums.py src/hscaffold/module/adoption/README.md src/hscaffold/model/module/adoption/README.md | `UNPARSABLE` is described as 'not valid JSON or TOML, or not of the shape its reader expects'. For a settings file, only text that does not parse, or a top level that is not a table, gives the gap. A table of another shape gives no rule and no gap. Say so, or record that case as a gap too. |
| src/hscaffold/core/instruction/setting/setting.py tests/core/instruction/setting/setting/test_line.py | `_located` starts its search at character 0 for each key path. A hook command whose text appears earlier in the file (in a deny entry, a matcher or a comment of another key) cites that earlier line. A value written with JSON escapes that `json.dumps` writes differently falls back to line 1. Search from the position of the key path's own key, and add a test for each case. |
| src/hscaffold/core/instruction/README.md | In the class table, the EnforcerIndex row says 'the names of the files it reads are `ENFORCER_INDEX_NAMES`'. That constant belongs to `InstructionReader` (core/instruction/reader.py:76), and `InstructionDocument` reads those names through its reader (document.py:146). EnforcerIndex does not read them itself. Write `InstructionReader.ENFORCER_INDEX_NAMES` so readers know where it lives. |
