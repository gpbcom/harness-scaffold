# 🎫 T6.07: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md)
- [Git host interface](../../technical/interfaces/git-host.md#operations)
- [📌 REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📏 BR-F6-05 One board item per phase, epic and ticket](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)
- [📏 BR-F6-02 Moving a card never changes a tracked file](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📌 REQ-T03-01 One interface for every Git host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)
- [📌 REQ-T03-02 GitHub](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)
- [📌 REQ-T03-03 GitLab](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)
- [📌 REQ-T03-04 Bitbucket](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md)
- [📌 REQ-T03-05 Plain Git, with the hosting features off](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [📝 UC-F3-04 Check for hand-edited managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)
- [🏗️ GitLab adapter](../../technical/adapters/gitlab.md#what-the-adapter-does)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
- [🕶️ Privacy](../../specs/05-non-functional/privacy.md)
- [📝 UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-22 15:34 | Plan written: 16 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-22 15:52 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-22 17:00 | No task owned tests/module/setup/generation/step/performer/test_performer.py: given to K14 | implementer | ➕ added |
| 2026-12-22 18:39 | No task owned src/hscaffold/module/lifecycle/README.md: given to K15 | doc-writer | ➕ added |
| 2026-12-22 18:39 | No task owned src/hscaffold/module/lifecycle/upgrade/render/render.py: given to K15 | doc-writer | ➕ added |
| 2026-12-22 18:39 | No task owned tests/module/lifecycle/upgrade/render/test_pipeline.py: given to K15 | doc-writer | ➕ added |
| 2026-12-22 18:59 | Integrate (Waves) | runner | ✅ 7 integrated, 0 blocked, not committed |
| 2026-12-22 18:59 | Wave 1: 7 of 7 tasks done | workers | ✅ |
| 2026-12-22 18:59 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-22 18:59 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-22 18:59 | Wave 3: 2 blocking file(s) sent to their owners: tests/module/board/issue/form/form/test_github.py, src/hscaffold/conf/templates/adapter/git/github/form/bug-report.yml | workers | 🔁 |
| 2026-12-22 18:59 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-22 18:59 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-22 18:59 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-22 18:59 | Wave 4: tests/module/setup/generation/step/performer/test_performer.py blocked K14 and no task owned it: given to K14, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-22 18:59 | Wave 4: 2 blocking file(s) sent to their owners: tests/module/setup/generation/step/file/test_issue_form.py, tests/module/setup/generation/step/performer/test_issue_form.py | workers | 🔁 |
| 2026-12-22 18:59 | Wave 4: K14 blocked again, by a new file src/hscaffold/module/board/issue/form/form.py, src/hscaffold/conf/templates/adapter/git/github/form/config.yml: its owner fixes it, one more retry | workflow | 🔁 |
| 2026-12-22 18:59 | Wave 4: 2 blocking file(s) sent to their owners: src/hscaffold/module/board/issue/form/form.py, src/hscaffold/conf/templates/adapter/git/github/form/config.yml | workers | 🔁 |
| 2026-12-22 18:59 | Waves: 3 blocking file(s) sent to their owners: tests/module/setup/generation/step/file/test_issue_form.py, tests/module/setup/generation/step/performer/test_issue_form.py, src/hscaffold/module/board/issue/form/form.py | workers | 🔁 |
| 2026-12-22 18:59 | Wave 4: 3 of 3 tasks done | workers | ✅ |
| 2026-12-22 18:59 | Integrate (Waves) | integrator | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-22 18:59 | Wave 5: 2 of 2 tasks done | workers | ✅ |
| 2026-12-22 18:59 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-22 18:59 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-22 18:59 | Verify 2 | verifier | ✅ passed |
| 2026-12-22 18:59 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 7 follow-ups |
| 2026-12-22 18:59 | Review: src/hscaffold/module/lifecycle/upgrade/render/render.py blocked FIX-K15+K14 and no task owned it: given to FIX-K15+K14, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-22 18:59 | Review: tests/module/lifecycle/upgrade/render/test_pipeline.py blocked FIX-K15+K14 and no task owned it: given to FIX-K15+K14, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-22 18:59 | Review: src/hscaffold/module/lifecycle/README.md blocked FIX-K15+K14 and no task owned it: given to FIX-K15+K14, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-22 18:59 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-22 18:59 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 3 follow-ups |
| 2026-12-22 18:59 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-22 19:27 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-22 19:27 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T6.07` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-22 15:22:00 |
| 🕒 Last activity | 2026-12-22 19:28:00 |
| ⏱️ **Overall ticket time** (first start to last activity) | **4h06m00s** |
| 🤖 Time with agents working (sum of runs) | 3h36m31s |
| ⏸️ Time between runs (approvals, fixes) | 29m28s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **26.36M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 44k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 94k | 1.83M | 4.55M | **6.47M** |
| 🔵 sonnet | 0k | 158k | 1.78M | 11.21M | **13.15M** |
| 🟣 opus | 0k | 103k | 418k | 6.22M | **6.75M** |
| **All models** | 0k | 356k | 4.02M | 21.98M | **26.36M** |

### 1. ticket-plan · 2026-12-22 15:22:00 to 15:35:10 · ⏱️ 13m09s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 15:22:00 | 15:23:20 | 1m19s | 3 |
| Check | 15:23:20 | 15:23:48 | 0m28s | 3 |
| Plan | 15:23:48 | 15:34:50 | 11m01s | 1 |
| Write | 15:34:50 | 15:35:10 | 0m19s | 2 |

Tokens of this run: 0k · 95k · 509k · 4.45M · **5.05M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T6.07 | 🟢 haiku | 15:22:00 | 15:22:08 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ claim T6.07 | 🟢 haiku | 15:22:08 | 15:22:20 | 0m12s | 0k | 0k | 32k | 34k | **67k** |
| ✅ ticket-writer T6.07 | 🔵 sonnet | 15:22:20 | 15:23:20 | 0m59s | 0k | 10k | 90k | 464k | **564k** |
| ✅ check TICKET.md T6.07 | 🟢 haiku | 15:23:20 | 15:23:28 | 0m08s | 0k | 0k | 32k | 35k | **68k** |
| ✅ ticket-writer fix T6.07 | 🔵 sonnet | 15:23:28 | 15:23:39 | 0m10s | 0k | 1k | 37k | 82k | **121k** |
| ✅ check TICKET.md T6.07 | 🟢 haiku | 15:23:39 | 15:23:48 | 0m08s | 0k | 0k | 3k | 64k | **68k** |
| ✅ planner T6.07 | 🟣 opus | 15:23:48 | 15:34:50 | 11m01s | 0k | 79k | 214k | 3.66M | **3.96M** |
| ✅ plan.py write T6.07 | 🟢 haiku | 15:34:50 | 15:34:54 | 0m04s | 0k | 0k | 32k | 35k | **67k** |
| ✅ check PLAN.md T6.07 | 🟢 haiku | 15:34:54 | 15:35:10 | 0m15s | 0k | 1k | 34k | 35k | **71k** |

### 2. ticket-run · 2026-12-22 15:53:04 to 19:01:14 · ⏱️ 3h08m09s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:53:04 | 15:53:48 | 0m43s | 4 |
| Waves | 15:53:48 | 17:59:58 | 2h06m10s | 39 |
| Verify | 17:59:58 | 18:36:48 | 36m49s | 7 |
| Review | 18:36:48 | 18:59:27 | 22m39s | 9 |
| Finish | 18:59:27 | 19:01:14 | 1m46s | 5 |

Tokens of this run: 0k · 247k · 3.13M · 17.16M · **20.54M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.07 | 🟢 haiku | 15:53:04 | 15:53:41 | 0m36s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T6.07 | 🟢 haiku | 15:53:41 | 15:53:46 | 0m05s | 0k | 1k | 33k | 35k | **69k** |
| ✅ outline 2/3 T6.07 | 🟢 haiku | 15:53:41 | 15:53:48 | 0m06s | 0k | 1k | 33k | 35k | **70k** |
| ✅ outline 3/3 T6.07 | 🟢 haiku | 15:53:41 | 15:53:47 | 0m05s | 0k | 1k | 33k | 35k | **70k** |
| ✅ K01 test-writer | 🔵 sonnet | 15:53:48 | 16:05:24 | 11m35s | 0k | 9k | 52k | 271k | **333k** |
| ✅ K02 test-writer | 🔵 sonnet | 15:53:49 | 16:05:23 | 11m34s | 0k | 3k | 46k | 216k | **266k** |
| ✅ K03 test-writer | 🔵 sonnet | 15:53:49 | 16:05:22 | 11m32s | 0k | 10k | 57k | 544k | **611k** |
| ✅ K04 test-writer | 🔵 sonnet | 15:53:50 | 16:05:26 | 11m36s | 0k | 11k | 66k | 617k | **695k** |
| ✅ K05 test-writer | 🔵 sonnet | 15:53:50 | 16:05:23 | 11m32s | 0k | 6k | 56k | 351k | **414k** |
| ✅ K06 test-writer | 🔵 sonnet | 15:53:51 | 16:05:28 | 11m36s | 0k | 3k | 39k | 337k | **381k** |
| ✅ K07 test-writer | 🔵 sonnet | 15:53:51 | 16:05:25 | 11m33s | 0k | 5k | 47k | 273k | **326k** |
| ✅ integrate Waves | 🟢 haiku | 16:05:28 | 16:05:39 | 0m11s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K08 implementer | 🔵 sonnet | 16:05:40 | 16:13:56 | 8m15s | 0k | 11k | 61k | 526k | **599k** |
| ✅ K09 implementer | 🔵 sonnet | 16:05:41 | 16:10:53 | 5m12s | 0k | 2k | 41k | 260k | **304k** |
| ✅ K10 implementer | 🔵 sonnet | 16:05:41 | 16:07:42 | 2m00s | 0k | 2k | 37k | 162k | **202k** |
| ✅ integrate Waves | 🟢 haiku | 16:13:56 | 16:14:05 | 0m09s | 0k | 0k | 35k | 31k | **68k** |
| ❌ K11 implementer | 🔵 sonnet | 16:14:06 | 16:18:29 | 4m23s | 0k | 7k | 59k | 476k | **544k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 16:18:30 | 16:18:48 | 0m18s | 0k | 0k | 33k | 118k | **153k** |
| ✅ K10 implementer (fix) | 🔵 sonnet | 16:18:31 | 16:19:25 | 0m54s | 0k | 1k | 33k | 117k | **153k** |
| ✅ integrate Waves | 🟢 haiku | 16:19:25 | 16:19:32 | 0m06s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K11 implementer | 🔵 sonnet | 16:19:32 | 16:23:44 | 4m11s | 0k | 7k | 62k | 670k | **741k** |
| ✅ integrate Waves | 🟢 haiku | 16:23:44 | 16:23:51 | 0m06s | 0k | 0k | 32k | 35k | **68k** |
| ✅ K12 implementer | 🔵 sonnet | 16:23:51 | 16:41:36 | 17m44s | 0k | 5k | 56k | 348k | **410k** |
| ✅ K13 implementer | 🔵 sonnet | 16:23:52 | 16:39:01 | 15m09s | 0k | 2k | 41k | 213k | **257k** |
| ❌ K14 implementer | 🔵 sonnet | 16:23:52 | 17:00:21 | 36m28s | 0k | 5k | 118k | 409k | **533k** |
| ✅ blocker claims Wave 4 | 🟢 haiku | 17:00:21 | 17:00:26 | 0m04s | 0k | 0k | 35k | 31k | **68k** |
| ✅ adopt Wave 4 | 🟢 haiku | 17:00:26 | 17:00:34 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 17:00:34 | 17:20:54 | 20m19s | 0k | 1k | 35k | 121k | **158k** |
| ✅ integrate Waves | 🟢 haiku | 17:20:54 | 17:21:01 | 0m06s | 0k | 0k | 32k | 35k | **68k** |
| ❌ K14 implementer | 🔵 sonnet | 17:21:01 | 17:27:57 | 6m55s | 0k | 5k | 54k | 610k | **670k** |
| ❌ K11 implementer (fix) | 🔵 sonnet | 17:27:58 | 17:28:42 | 0m44s | 0k | 3k | 47k | 421k | **472k** |
| ❌ K10 implementer (fix) | 🔵 sonnet | 17:27:58 | 17:28:25 | 0m26s | 0k | 2k | 44k | 264k | **311k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 17:28:43 | 17:39:06 | 10m23s | 0k | 1k | 37k | 246k | **285k** |
| ❌ K11 implementer (fix) | 🔵 sonnet | 17:28:43 | 17:29:26 | 0m43s | 0k | 3k | 46k | 415k | **465k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 17:39:06 | 17:43:03 | 3m56s | 0k | 0k | 41k | 75k | **117k** |
| ✅ integrate Waves | 🟢 haiku | 17:43:03 | 17:43:10 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K11 implementer (fix) | 🔵 sonnet | 17:43:11 | 17:53:30 | 10m19s | 0k | 5k | 58k | 820k | **883k** |
| ❌ K10 implementer (fix) | 🔵 sonnet | 17:43:11 | 17:45:17 | 2m05s | 0k | 2k | 39k | 254k | **297k** |
| ✅ integrate Waves | 🟢 haiku | 17:53:30 | 17:53:37 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K14 implementer | 🔵 sonnet | 17:53:37 | 17:57:43 | 4m06s | 0k | 3k | 47k | 232k | **282k** |
| ✅ integrate Waves | 🟢 haiku | 17:57:43 | 17:57:52 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K15 doc-writer | 🟢 haiku | 17:57:52 | 17:59:14 | 1m21s | 0k | 16k | 84k | 1.29M | **1.39M** |
| ✅ K16 doc-writer | 🟢 haiku | 17:57:53 | 17:58:50 | 0m57s | 0k | 9k | 60k | 793k | **863k** |
| ✅ integrate Waves | 🟢 haiku | 17:59:14 | 17:59:20 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ integrator Waves | 🔵 sonnet | 17:59:20 | 17:59:58 | 0m37s | 0k | 2k | 64k | 547k | **613k** |
| ✅ verifier round 1 | 🟢 haiku | 17:59:58 | 18:13:49 | 13m50s | 0k | 1k | 66k | 43k | **111k** |
| ✅ verdict page 0 | 🟢 haiku | 18:13:49 | 18:14:05 | 0m15s | 0k | 4k | 36k | 35k | **76k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 18:14:05 | 18:23:40 | 9m34s | 0k | 1k | 37k | 78k | **116k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 18:14:06 | 18:21:51 | 7m44s | 0k | 1k | 37k | 118k | **157k** |
| ✅ integrate Verify | 🟢 haiku | 18:23:40 | 18:23:48 | 0m07s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier round 2 | 🟢 haiku | 18:23:48 | 18:36:35 | 12m47s | 0k | 0k | 66k | 4k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 18:36:35 | 18:36:48 | 0m13s | 0k | 3k | 38k | 31k | **73k** |
| ✅ reviewer round 1 | 🟣 opus | 18:36:48 | 18:39:28 | 2m39s | 0k | 17k | 127k | 1.97M | **2.11M** |
| ❌ FIX-K15+K14 doc-writer (fix) | 🟢 haiku | 18:39:28 | 18:39:46 | 0m17s | 0k | 2k | 42k | 116k | **160k** |
| ✅ blocker claims Review | 🟢 haiku | 18:39:46 | 18:39:51 | 0m04s | 0k | 0k | 33k | 35k | **68k** |
| ✅ adopt Review | 🟢 haiku | 18:39:51 | 18:39:58 | 0m07s | 0k | 0k | 32k | 34k | **68k** |
| ✅ FIX-K15+K14 doc-writer (fix) | 🟢 haiku | 18:39:59 | 18:44:51 | 4m51s | 0k | 7k | 59k | 549k | **616k** |
| ✅ integrate Review | 🟢 haiku | 18:44:51 | 18:44:58 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 18:44:58 | 18:58:06 | 13m07s | 0k | 0k | 69k | 38k | **108k** |
| ✅ verdict page 0 | 🟢 haiku | 18:58:07 | 18:58:20 | 0m13s | 0k | 3k | 35k | 34k | **74k** |
| ✅ reviewer round 2 | 🟣 opus | 18:58:20 | 18:59:27 | 1m07s | 0k | 7k | 77k | 592k | **676k** |
| ✅ events T6.07 | 🟢 haiku | 18:59:27 | 18:59:40 | 0m12s | 0k | 3k | 37k | 36k | **77k** |
| ✅ scribe T6.07 | 🟢 haiku | 18:59:40 | 19:00:08 | 0m27s | 0k | 6k | 49k | 270k | **326k** |
| ✅ explainer T6.07 | 🔵 sonnet | 18:59:40 | 19:01:05 | 1m24s | 0k | 12k | 77k | 498k | **589k** |
| ✅ docs check T6.07 1 | 🟢 haiku | 19:01:05 | 19:01:09 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| ✅ timings T6.07 | 🟢 haiku | 19:01:09 | 19:01:14 | 0m04s | 0k | 0k | 32k | 35k | **68k** |

### 3. ticket-run · 2026-12-22 19:12:48 to 19:28:00 · ⏱️ 15m12s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 19:12:48 | 19:13:22 | 0m33s | 4 |
| Waves | | | not run | 0 |
| Verify | 19:13:22 | 19:27:34 | 14m12s | 2 |
| Review | | | not run | 0 |
| Finish | 19:27:34 | 19:28:00 | 0m26s | 5 |

Tokens of this run: 0k · 13k · 381k · 370k · **765k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.07 | 🟢 haiku | 19:12:48 | 19:13:15 | 0m27s | 0k | 3k | 37k | 37k | **78k** |
| ✅ outline 1/3 T6.07 | 🟢 haiku | 19:13:15 | 19:13:21 | 0m05s | 0k | 1k | 34k | 35k | **71k** |
| ✅ outline 2/3 T6.07 | 🟢 haiku | 19:13:15 | 19:13:21 | 0m06s | 0k | 1k | 34k | 35k | **71k** |
| ✅ outline 3/3 T6.07 | 🟢 haiku | 19:13:15 | 19:13:22 | 0m06s | 0k | 1k | 34k | 35k | **71k** |
| ✅ verifier round 1 | 🟢 haiku | 19:13:22 | 19:27:21 | 13m59s | 0k | 0k | 63k | 9k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 19:27:21 | 19:27:34 | 0m13s | 0k | 3k | 36k | 36k | **76k** |
| ✅ events T6.07 | 🟢 haiku | 19:27:34 | 19:27:44 | 0m09s | 0k | 0k | 33k | 36k | **70k** |
| ✅ docs check T6.07 1 | 🟢 haiku | 19:27:44 | 19:27:48 | 0m04s | 0k | 0k | 33k | 36k | **70k** |
| ✅ explainer T6.07 (fix links) | 🔵 sonnet | 19:27:48 | 19:27:54 | 0m05s | 0k | 0k | 33k | 41k | **75k** |
| ✅ docs check T6.07 2 | 🟢 haiku | 19:27:54 | 19:27:58 | 0m04s | 0k | 0k | 3k | 66k | **70k** |
| 🔄 integrator finish T6.07 | 🔵 sonnet | 19:27:58 | 19:28:00 | 0m02s | 0k | 0k | 36k | 0k | **36k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/extension/adapter/pm/tool.py src/hscaffold/extension/adapter/git/label/label.py src/hscaffold/module/board/issue/approval/approval.py | `ApprovalLabelGuard` runs only inside `IssueApproval.remove`. `ProjectToolAdapter.remove_label` (and the host side) can still remove `needs-maintainer-approval` with no caller check. Today no engine path calls it outside `IssueApproval`, but the guard should move into the adapters' own call path: a caller on the PM adapter, or a reserved operation of `GitHostAdapter`, now that T6.08 has merged host.py. This should be a later ticket. |
| src/hscaffold/extension/adapter/git/github/github.py docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md | UC-F6-07 names `.github/ISSUE_TEMPLATE/bug.yml` and `feature.yml`. The existing adapter writes `bug-report.yml` and `feature-request.yml`. Either align the adapter's `ISSUE_FORMS` or record the names in the use case (it is Proposed). |
| src/hscaffold/conf/templates/adapter/git/github/form/bug-report.yml src/hscaffold/conf/templates/adapter/git/github/form/feature-request.yml src/hscaffold/conf/templates/adapter/git/gitlab/issue/bug.md src/hscaffold/conf/templates/adapter/git/gitlab/issue/feature.md | `IssueFormRender._values` passes `bug-label` and `feature-label` from the `board-issue` catalogue, but the templates hard-code `USER-REPORTED-BUG` and `USER-FEATURE-REQUEST`. Use the placeholders so that a change to app.yaml reaches the forms. |
| src/hscaffold/module/board/issue/form/form.py src/hscaffold/module/setup/generation/step/performer/performer.py | When `git.repository` is not set, `config.yml` is skipped. Blank issues then stay on and the security policy is not linked, and the person only sees a WARNING log because nothing reads `IssueFormReport` (init summary or doctor). Surface the skipped reason to the person, for example in the step's reason or the doctor line planned for later. |
| src/hscaffold/module/board/README.md | It says the forms come from `conf/templates/adapter/git/<host>/issue/`. GitHub's are in `form/`. Name both folders. |
| src/hscaffold/module/board/issue/form/form.py tests/module/board/issue/form/form/test_gitlab.py | GitLab's Markdown templates have no form fields, and the adapter logs that as a degradation. But `IssueFormReport.degradation` is `None` for GitLab, so a report reader cannot see it. Consider letting the adapter return the degradation alongside the files, in a later ticket. |
| src/hscaffold/conf/app.yaml src/hscaffold/model/module/board/issue/label/label.py | `board.approval-label`, `board.issue-labels` and `board.issue-forms` are project keys in the use case. They are implemented as an engine catalogue section `board-issue`, and `issue-forms` is always on. Record this in IMPLEMENTATION.md, or move the keys to harness.yaml when the use case is confirmed. |
| src/hscaffold/module/board/README.md | Line 73 says the `upgrade` refresh of the issue forms 'is built with T6.08'. This ticket builds it, in `ScopeRender._pipeline`, and T6.08 is only a merged prerequisite. Say 'is built here, beside the pipeline refresh' or drop the ticket name. |
| tests/module/lifecycle/upgrade/render/test_pipeline.py | The new test proves that the render holds the forms with the same bytes, and UpgradeDiff takes its input from that render. Add an explicit test one level up: an upgrade of a GitHub project whose manifest lists the forms reports none of them as `removed`. Also add a GitLab case, and a host change from GitHub to GitLab or plain that drops the GitHub forms, since the lifecycle README now claims both. |
| src/hscaffold/module/lifecycle/upgrade/render/render.py | The forms are gated on the manifest listing any Git-host `ci` entry. So the first upgrade of a project that has a pipeline but was generated before T6.07 adds the forms instead of leaving them out. That is how upgrade treats any new managed file, but it differs from the D47 stance on pipelines. Record this choice in IMPLEMENTATION.md, or gate the forms on a manifest entry for the forms themselves. |
