# 🎫 T4.17: Pipelines of projects with images, an API or front ends: progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md)
- [📌 REQ-T03-06: The CI pipeline of each host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
- [📌 REQ-T07-03: Overrides merged at every generation](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)
- [📜 D42: CI minutes spent where they find faults](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/module/setup/generation/pipeline/project/project.py src/hscaffold/conf/templates/adapter/git/github/pipeline/project/image.yml src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/image.yml src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/image.yml | The images job runs `docker push` without logging in to a registry first, and it does so on every pull_request event. On hosted runners the push fails before the signing step is reached, and fork pull requests get no write token. REQ-T03-08 says nothing about the login or about which events should push, so record this as an open question for the owner, for example a `login-command` key or pushing only from the main and development branches, and do not invent the answer here. |
| src/hscaffold/conf/templates/adapter/git/github/pipeline/project/playwright.yml | When `git diff "$BASE" HEAD` fails (empty BASE, a zero `before` SHA, or a force-push), `run` stays false and Playwright is skipped without any message. Default `run=true` when the diff cannot be computed, so an unknown base runs the tests instead of hiding them. The hard-coded job id `changes` could also collide with a pack's job id. |
| tests/extension/adapter/git/pipeline/project/test_playwright.py | Criterion 2 is tested only by the shape of the filter. Add one test that runs the rendered GitHub filter script with bash in a temporary git repository, and checks run=false for a change outside the watched paths and run=true for a change under frontend/web/. The GitHub branch of test_no_path_outside_the_three_is_watched only checks words that hold `**`, so it is weak. |
| src/hscaffold/module/setup/generation/pipeline/render.py | The project jobs are appended only after `if not jobs: return {}, {}`. A project whose packs give no CI step therefore gets no pipeline, even when it sets images or API documents. State this in the module/setup README, or render the project jobs on their own. |
| src/hscaffold/model/core/config/git/pipeline/config.py | `stack-files` set without any front end is accepted and then silently ignored, because is_empty() is true. Either refuse it as SEPipelineConfigNoPlaywright does, or say in the model README that it does nothing on its own. |
| src/hscaffold/module/setup/generation/pipeline/project/project.py | The shell lines of each step (the docker build and push, the sign retry loop, the cp/cmp/rm of the exports) are written in Python, not in the templates. Consider moving them into the host parts or a catalogue, so a host can change them without a code change. The `{seed}=N {export-command}` prefix also applies only to the first simple command of a compound export command, so document that in the model README. |
| src/hscaffold/conf/templates/adapter/git/github/pipeline/project/document.yml | GitHub's document.yml has a redundant `# {{ id }}` comment above `{{ id }}:` that its other three parts do not have. Drop it. |
| docs/tickets/T4.17/TICKET.md | 'What it delivers' still names the templates under src/hscaffold/extension/adapter/git/<host>/templates/, but they now live in src/hscaffold/conf/templates/adapter/git/<host>/pipeline/project/, as AGENT.md and T5.28 require. Align the wording, or record it as an assumption. |

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-19 18:12 | Plan written: 12 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-19 18:39 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-19 20:28 | No task owned src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/job.yml: given to K11 | implementer | ➕ added |
| 2026-12-19 20:45 | Fixer added src/hscaffold/conf/templates/adapter/git/github/pipeline/project/document.yml to K09 | implementer | ➕ added |
| 2026-12-19 21:24 | Integrate (Waves) | runner | ✅ 7 integrated, 0 blocked, not committed |
| 2026-12-19 21:24 | Wave 1: 7 of 7 tasks done | workers | ✅ |
| 2026-12-19 21:24 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 21:24 | Wave 2: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 21:24 | Wave 3: 2 blocking file(s) sent to their owners: tests/extension/adapter/git/pipeline/project/test_openapi.py, tests/extension/adapter/git/pipeline/project/test_playwright.py | workers | 🔁 |
| 2026-12-19 21:24 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-19 21:24 | Wave 3: K09 blocked again, by tests/extension/adapter/git/pipeline/project/test_openapi.py with a new problem: its owner fixes it, one more retry | workflow | 🔁 |
| 2026-12-19 21:24 | Wave 3: 1 blocking file(s) sent to their owners: tests/extension/adapter/git/pipeline/project/test_openapi.py | workers | 🔁 |
| 2026-12-19 21:24 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 21:24 | Wave 4: src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/job.yml blocked K11 and no task owned it: given to K11, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-19 21:24 | Wave 4: 1 blocking file(s) sent to their owners: tests/extension/adapter/git/pipeline/project/test_playwright.py | workers | 🔁 |
| 2026-12-19 21:24 | Wave 4: K11 blocked again, by a new file src/hscaffold/module/setup/generation/pipeline/project/project.py: its owner fixes it, one more retry | workflow | 🔁 |
| 2026-12-19 21:24 | Wave 4: 1 blocking file(s) sent to their owners: src/hscaffold/module/setup/generation/pipeline/project/project.py | workers | 🔁 |
| 2026-12-19 21:24 | Wave 4: 1 of 2 tasks done | workers | ❌ |
| 2026-12-19 21:24 | Stopped in wave 4: K11 not done | workflow | ❌ |
| 2026-12-19 21:27 | The person approved the plan change: K11 also owns gitlab and bitbucket pipeline/project/document.yml, which no task owned | 👤 person | 🟢 |
| 2026-12-19 23:06 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 23:06 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 23:06 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 23:06 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-19 23:06 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-19 23:06 | Verify 2 | verifier | ✅ passed |
| 2026-12-19 23:06 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 8 follow-ups |
| 2026-12-19 23:06 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 23:06 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 0 follow-ups |
| 2026-12-19 23:06 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-21 09:00 | The person reviewed the code and approved the push | 👤 person | 🟢 |
| 2026-12-21 09:16 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-21 09:16 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T4.17` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-19 17:58:11 |
| 🕒 Last activity | 2026-12-21 09:16:48 |
| ⏱️ **Overall ticket time** (first start to last activity) | **39h18m37s** |
| 🤖 Time with agents working (sum of runs) | 4h54m30s |
| ⏸️ Time between runs (approvals, fixes) | 34h24m06s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **19.89M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 38k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 70k | 1.90M | 2.42M | **4.39M** |
| 🔵 sonnet | 0k | 159k | 1.36M | 10.93M | **12.45M** |
| 🟣 opus | 0k | 93k | 280k | 2.68M | **3.06M** |
| **All models** | 0k | 323k | 3.54M | 16.03M | **19.89M** |

### 1. ticket-plan · 2026-12-19 17:58:11 to 18:13:04 · ⏱️ 14m53s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 17:58:11 | 18:00:58 | 2m46s | 3 |
| Check | 18:01:00 | 18:02:32 | 1m32s | 1 |
| Plan | 18:02:33 | 18:12:42 | 10m09s | 1 |
| Write | 18:12:42 | 18:13:04 | 0m22s | 2 |

Tokens of this run: 0k · 84k · 327k · 1.77M · **2.18M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T4.17 | 🟢 haiku | 17:58:11 | 17:58:19 | 0m07s | 0k | 0k | 32k | 34k | **66k** |
| ✅ claim T4.17 | 🟢 haiku | 17:58:20 | 17:59:27 | 1m06s | 0k | 0k | 32k | 34k | **66k** |
| ✅ ticket-writer T4.17 | 🔵 sonnet | 17:59:28 | 18:00:58 | 1m29s | 0k | 7k | 53k | 473k | **534k** |
| ✅ check TICKET.md T4.17 | 🟢 haiku | 18:01:00 | 18:02:32 | 1m32s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T4.17 | 🟣 opus | 18:02:33 | 18:12:42 | 10m09s | 0k | 73k | 111k | 1.12M | **1.31M** |
| ✅ plan.py write T4.17 | 🟢 haiku | 18:12:42 | 18:12:48 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T4.17 | 🟢 haiku | 18:12:49 | 18:13:04 | 0m14s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2026-12-19 18:40:52 to 21:24:14 · ⏱️ 2h43m22s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 18:40:52 | 18:42:06 | 1m13s | 4 |
| Waves | 18:42:07 | 21:24:14 | 2h42m07s | 29 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 148k · 1.61M · 9.83M · **11.58M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.17 | 🟢 haiku | 18:40:52 | 18:41:31 | 0m38s | 0k | 3k | 36k | 36k | **75k** |
| ✅ outline 1/3 T4.17 | 🟢 haiku | 18:41:31 | 18:41:38 | 0m06s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T4.17 | 🟢 haiku | 18:41:31 | 18:42:06 | 0m34s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 3/3 T4.17 | 🟢 haiku | 18:41:31 | 18:42:01 | 0m29s | 0k | 1k | 33k | 34k | **69k** |
| ✅ K01 test-writer | 🔵 sonnet | 18:42:07 | 18:44:55 | 2m47s | 0k | 9k | 49k | 184k | **243k** |
| ✅ K02 test-writer | 🔵 sonnet | 18:42:08 | 18:44:43 | 2m35s | 0k | 5k | 44k | 266k | **315k** |
| ✅ K03 test-writer | 🔵 sonnet | 18:42:08 | 18:46:36 | 4m28s | 0k | 3k | 40k | 258k | **302k** |
| ✅ K04 test-writer | 🔵 sonnet | 18:42:08 | 18:46:28 | 4m19s | 0k | 5k | 42k | 310k | **358k** |
| ✅ K05 test-writer | 🔵 sonnet | 18:42:09 | 18:44:55 | 2m46s | 0k | 4k | 45k | 315k | **366k** |
| ✅ K06 test-writer | 🔵 sonnet | 18:42:09 | 18:45:43 | 3m34s | 0k | 5k | 45k | 410k | **462k** |
| ✅ K07 test-writer | 🔵 sonnet | 18:42:10 | 18:46:48 | 4m38s | 0k | 6k | 55k | 357k | **419k** |
| ✅ integrate Waves | 🟢 haiku | 18:46:48 | 18:49:50 | 3m02s | 0k | 0k | 32k | 35k | **68k** |
| ✅ K08 implementer | 🔵 sonnet | 18:49:52 | 18:54:10 | 4m17s | 0k | 14k | 65k | 585k | **665k** |
| ✅ integrate Waves | 🟢 haiku | 18:55:43 | 19:17:27 | 21m44s | 0k | 0k | 62k | 6k | **69k** |
| ❌ K09 implementer | 🔵 sonnet | 19:17:28 | 19:36:25 | 18m56s | 0k | 19k | 84k | 1.95M | **2.05M** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 19:36:25 | 19:39:51 | 3m25s | 0k | 1k | 41k | 168k | **211k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 19:36:26 | 19:37:07 | 0m40s | 0k | 1k | 39k | 119k | **160k** |
| ✅ integrate Waves | 🟢 haiku | 19:39:51 | 19:40:05 | 0m13s | 0k | 0k | 33k | 35k | **69k** |
| ❌ K09 implementer | 🔵 sonnet | 19:40:07 | 19:53:15 | 13m08s | 0k | 19k | 82k | 1.29M | **1.40M** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 19:55:24 | 19:55:48 | 0m24s | 0k | 1k | 37k | 117k | **155k** |
| ✅ integrate Waves | 🟢 haiku | 19:55:48 | 19:56:01 | 0m12s | 0k | 0k | 33k | 35k | **68k** |
| ✅ K09 implementer | 🔵 sonnet | 19:56:03 | 20:04:17 | 8m13s | 0k | 16k | 75k | 1.12M | **1.21M** |
| ✅ integrate Waves | 🟢 haiku | 20:06:07 | 20:27:23 | 21m15s | 0k | 0k | 62k | 6k | **69k** |
| ✅ K10 implementer | 🔵 sonnet | 20:27:24 | 20:27:56 | 0m32s | 0k | 1k | 38k | 167k | **206k** |
| ❌ K11 implementer | 🔵 sonnet | 20:27:24 | 20:28:31 | 1m06s | 0k | 4k | 49k | 422k | **476k** |
| ✅ adopt Wave 4 | 🟢 haiku | 20:28:34 | 20:28:43 | 0m09s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 20:28:45 | 20:29:17 | 0m32s | 0k | 1k | 35k | 122k | **159k** |
| ✅ integrate Waves | 🟢 haiku | 20:29:21 | 20:29:39 | 0m18s | 0k | 0k | 33k | 35k | **69k** |
| ❌ K11 implementer | 🔵 sonnet | 20:29:41 | 20:32:53 | 3m12s | 0k | 5k | 46k | 598k | **650k** |
| ✅ K09 implementer (fix) | 🔵 sonnet | 20:32:56 | 20:35:13 | 2m16s | 0k | 2k | 45k | 231k | **278k** |
| ✅ integrate Waves | 🟢 haiku | 20:44:53 | 21:02:37 | 17m43s | 0k | 0k | 62k | 6k | **69k** |
| ❌ K11 implementer | 🔵 sonnet | 21:02:38 | 21:04:24 | 1m46s | 0k | 4k | 50k | 450k | **506k** |
| ✅ integrate Waves | 🟢 haiku | 21:04:26 | 21:24:02 | 19m35s | 0k | 0k | 62k | 6k | **69k** |
| ✅ events T4.17 | 🟢 haiku | 21:24:04 | 21:24:14 | 0m10s | 0k | 2k | 36k | 36k | **75k** |

### 3. ticket-run · 2026-12-19 21:27:48 to 23:08:09 · ⏱️ 1h40m20s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 21:27:48 | 21:31:52 | 4m03s | 4 |
| Waves | 21:31:53 | 21:36:42 | 4m49s | 4 |
| Verify | 21:36:45 | 22:25:42 | 48m56s | 7 |
| Review | 22:25:42 | 23:06:22 | 40m39s | 6 |
| Finish | 23:06:22 | 23:08:09 | 1m46s | 5 |

Tokens of this run: 0k · 79k · 1.23M · 4.08M · **5.39M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.17 | 🟢 haiku | 21:27:48 | 21:29:54 | 2m05s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/3 T4.17 | 🟢 haiku | 21:29:54 | 21:31:52 | 1m57s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 2/3 T4.17 | 🟢 haiku | 21:29:54 | 21:30:52 | 0m57s | 0k | 1k | 32k | 34k | **68k** |
| ✅ outline 3/3 T4.17 | 🟢 haiku | 21:29:54 | 21:31:43 | 1m49s | 0k | 1k | 32k | 34k | **68k** |
| ✅ K11 implementer | 🔵 sonnet | 21:31:53 | 21:33:01 | 1m08s | 0k | 2k | 40k | 213k | **257k** |
| ✅ integrate Waves | 🟢 haiku | 21:33:04 | 21:33:57 | 0m52s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K12 doc-writer | 🟢 haiku | 21:33:59 | 21:36:34 | 2m34s | 0k | 10k | 82k | 766k | **859k** |
| ✅ integrate Waves | 🟢 haiku | 21:36:34 | 21:36:42 | 0m08s | 0k | 0k | 32k | 34k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 21:36:45 | 21:56:41 | 19m56s | 0k | 1k | 64k | 9k | **76k** |
| ✅ verdict page 0 | 🟢 haiku | 21:56:42 | 21:57:00 | 0m18s | 0k | 4k | 36k | 35k | **76k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 21:57:01 | 22:07:24 | 10m23s | 0k | 1k | 37k | 125k | **163k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 21:57:01 | 22:07:30 | 10m28s | 0k | 1k | 38k | 169k | **209k** |
| ✅ integrate Verify | 🟢 haiku | 22:07:31 | 22:07:41 | 0m10s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier round 2 | 🟢 haiku | 22:07:42 | 22:23:14 | 15m32s | 0k | 0k | 72k | 0k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 22:23:16 | 22:25:42 | 2m25s | 0k | 2k | 35k | 35k | **73k** |
| ✅ reviewer round 1 | 🟣 opus | 22:25:42 | 22:28:27 | 2m44s | 0k | 17k | 122k | 1.36M | **1.50M** |
| ✅ K12 doc-writer (fix) | 🟢 haiku | 22:28:28 | 22:28:49 | 0m21s | 0k | 2k | 36k | 161k | **200k** |
| ✅ integrate Review | 🟢 haiku | 22:28:50 | 22:28:59 | 0m08s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier after review 1 | 🟢 haiku | 22:29:01 | 23:05:39 | 36m38s | 0k | 0k | 71k | 0k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 23:05:40 | 23:05:54 | 0m13s | 0k | 3k | 38k | 32k | **73k** |
| ✅ reviewer round 2 | 🟣 opus | 23:05:54 | 23:06:22 | 0m27s | 0k | 2k | 46k | 201k | **250k** |
| ✅ events T4.17 | 🟢 haiku | 23:06:22 | 23:06:30 | 0m07s | 0k | 1k | 34k | 35k | **70k** |
| ✅ scribe T4.17 | 🟢 haiku | 23:06:31 | 23:06:55 | 0m23s | 0k | 4k | 44k | 118k | **168k** |
| ✅ explainer T4.17 | 🔵 sonnet | 23:06:31 | 23:07:53 | 1m22s | 0k | 11k | 96k | 461k | **569k** |
| ✅ docs check T4.17 1 | 🟢 haiku | 23:07:53 | 23:08:00 | 0m06s | 0k | 0k | 32k | 35k | **68k** |
| ✅ timings T4.17 | 🟢 haiku | 23:08:02 | 23:08:09 | 0m06s | 0k | 0k | 32k | 35k | **68k** |

### 4. ticket-run · 2026-12-21 09:00:53 to 09:16:48 · ⏱️ 15m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 09:00:53 | 09:04:19 | 3m25s | 4 |
| Waves | | | not run | 0 |
| Verify | 09:04:21 | 09:16:13 | 11m52s | 2 |
| Review | | | not run | 0 |
| Finish | 09:16:13 | 09:16:48 | 0m35s | 5 |

Tokens of this run: 0k · 10k · 377k · 357k · **745k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.17 | 🟢 haiku | 09:00:53 | 09:03:02 | 2m08s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T4.17 | 🟢 haiku | 09:03:02 | 09:04:19 | 1m17s | 0k | 0k | 33k | 35k | **69k** |
| ✅ outline 2/3 T4.17 | 🟢 haiku | 09:03:02 | 09:03:19 | 0m17s | 0k | 1k | 33k | 35k | **69k** |
| ✅ outline 3/3 T4.17 | 🟢 haiku | 09:03:02 | 09:03:09 | 0m07s | 0k | 1k | 33k | 35k | **70k** |
| ✅ verifier round 1 | 🟢 haiku | 09:04:21 | 09:16:03 | 11m42s | 0k | 0k | 62k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 09:16:03 | 09:16:13 | 0m09s | 0k | 1k | 35k | 35k | **71k** |
| ✅ events T4.17 | 🟢 haiku | 09:16:13 | 09:16:21 | 0m08s | 0k | 0k | 33k | 35k | **68k** |
| ✅ docs check T4.17 1 | 🟢 haiku | 09:16:21 | 09:16:28 | 0m07s | 0k | 0k | 32k | 35k | **68k** |
| ✅ explainer T4.17 (fix links) | 🔵 sonnet | 09:16:28 | 09:16:37 | 0m09s | 0k | 0k | 38k | 34k | **73k** |
| ✅ docs check T4.17 2 | 🟢 haiku | 09:16:37 | 09:16:46 | 0m08s | 0k | 0k | 3k | 64k | **68k** |
| 🔄 integrator finish T4.17 | 🔵 sonnet | 09:16:46 | 09:16:48 | 0m01s | 0k | 0k | 35k | 0k | **35k** |
<!-- /timings -->
