# 🎫 T5.19: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F3-08](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)
- [📜 D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [🗃️ E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)
- [📌 REQ-T01-07](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)
- [📌 REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)
- [📝 UC-F3-09 Install a pack from a Git repository](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md)
- [📏 BR-F3-07 An upgrade shows its changes before it writes](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)
- [📏 BR-F3-08 Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📏 BR-F5-12 No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- [📏 BR-F5-13 A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
- [📌 REQ-T05-09 Packs and agent instructions are provider-neutral](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)
- [📌 REQ-T06-14 The engine runs versioned workflow packs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📜 D49 Nothing is written without the person's approval, nor into the engine's own repository](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)
- [🔌 I-T01-02 harness.yaml schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [Configuration](../../technical/configuration.md#orchestrator)
- [🖥️ S-F3-01: Upgrade preview](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-24 15:16 | Plan written: 19 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-24 15:18 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-24 17:22 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-24 17:22 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-24 17:22 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-24 17:22 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-24 17:22 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-24 17:22 | Wave 3: 4 of 4 tasks done | workers | ✅ |
| 2026-12-24 17:22 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-24 17:22 | Integrate (Waves) | integrator | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-24 17:22 | Wave 5: 2 of 2 tasks done | workers | ✅ |
| 2026-12-24 17:22 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-24 17:22 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-24 17:22 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-24 17:22 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-24 17:22 | Verify 2 | verifier | ✅ passed |
| 2026-12-24 17:22 | Review 1 (full) | reviewer | ✅ 0 blocking, 4 follow-ups |
| 2026-12-24 17:22 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-24 17:49 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-24 17:49 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T5.19` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-24 15:01:33 |
| 🕒 Last activity | 2026-12-24 17:49:50 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h48m16s** |
| 🤖 Time with agents working (sum of runs) | 1h55m06s |
| ⏸️ Time between runs (approvals, fixes) | 53m10s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **20.32M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 34k · 46k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 91k | 1.26M | 2.89M | **4.25M** |
| 🔵 sonnet | 0k | 211k | 1.65M | 8.59M | **10.45M** |
| 🟣 opus | 0k | 106k | 331k | 5.19M | **5.62M** |
| **All models** | 0k | 409k | 3.24M | 16.67M | **20.32M** |

### 1. ticket-plan · 2026-12-24 15:01:33 to 15:16:22 · ⏱️ 14m49s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 15:01:33 | 15:03:12 | 1m38s | 3 |
| Check | 15:03:13 | 15:03:22 | 0m08s | 1 |
| Plan | 15:03:22 | 15:16:02 | 12m39s | 1 |
| Write | 15:16:02 | 15:16:22 | 0m20s | 2 |

Tokens of this run: 0k · 112k · 518k · 4.64M · **5.27M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T5.19 | 🟢 haiku | 15:01:33 | 15:01:40 | 0m06s | 0k | 0k | 33k | 35k | **68k** |
| ✅ claim T5.19 | 🟢 haiku | 15:01:41 | 15:01:47 | 0m06s | 0k | 0k | 33k | 35k | **68k** |
| ✅ ticket-writer T5.19 | 🔵 sonnet | 15:01:48 | 15:03:12 | 1m24s | 0k | 15k | 145k | 910k | **1.07M** |
| ✅ check TICKET.md T5.19 | 🟢 haiku | 15:03:13 | 15:03:22 | 0m08s | 0k | 0k | 33k | 35k | **69k** |
| ✅ planner T5.19 | 🟣 opus | 15:03:22 | 15:16:02 | 12m39s | 0k | 94k | 206k | 3.55M | **3.86M** |
| ✅ plan.py write T5.19 | 🟢 haiku | 15:16:02 | 15:16:07 | 0m04s | 0k | 0k | 33k | 35k | **68k** |
| ✅ check PLAN.md T5.19 | 🟢 haiku | 15:16:07 | 15:16:22 | 0m15s | 0k | 1k | 34k | 36k | **72k** |

### 2. ticket-run · 2026-12-24 16:03:41 to 17:25:36 · ⏱️ 1h21m54s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 16:03:41 | 16:04:32 | 0m50s | 2 |
| Waves | 16:04:32 | 16:43:37 | 39m04s | 26 |
| Verify | 16:43:37 | 17:19:53 | 36m15s | 6 |
| Review | 17:19:53 | 17:22:07 | 2m13s | 1 |
| Finish | 17:22:07 | 17:25:36 | 3m28s | 5 |

Tokens of this run: 0k · 285k · 2.45M · 11.85M · **14.59M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.19 | 🟢 haiku | 16:03:41 | 16:04:20 | 0m38s | 0k | 3k | 39k | 33k | **76k** |
| ✅ outline 1/1 T5.19 | 🟢 haiku | 16:04:20 | 16:04:32 | 0m11s | 0k | 3k | 35k | 35k | **73k** |
| ✅ K01 test-writer | 🔵 sonnet | 16:04:32 | 16:07:58 | 3m25s | 0k | 12k | 71k | 186k | **271k** |
| ✅ K02 test-writer | 🔵 sonnet | 16:04:33 | 16:06:45 | 2m12s | 0k | 3k | 46k | 181k | **231k** |
| ✅ K03 test-writer | 🔵 sonnet | 16:04:34 | 16:07:59 | 3m25s | 0k | 13k | 77k | 346k | **437k** |
| ✅ K04 test-writer | 🔵 sonnet | 16:04:34 | 16:07:33 | 2m59s | 0k | 9k | 67k | 459k | **536k** |
| ✅ K05 test-writer | 🔵 sonnet | 16:04:35 | 16:07:46 | 3m11s | 0k | 9k | 88k | 534k | **631k** |
| ✅ K06 test-writer | 🔵 sonnet | 16:04:35 | 16:11:48 | 7m13s | 0k | 26k | 144k | 1.24M | **1.41M** |
| ✅ K07 test-writer | 🔵 sonnet | 16:04:36 | 16:08:37 | 4m00s | 0k | 11k | 77k | 479k | **568k** |
| ✅ K08 test-writer | 🔵 sonnet | 16:04:37 | 16:12:31 | 7m54s | 0k | 6k | 60k | 437k | **504k** |
| ✅ integrate Waves | 🟢 haiku | 16:12:31 | 16:12:44 | 0m12s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K09 implementer | 🔵 sonnet | 16:12:45 | 16:18:45 | 5m59s | 0k | 10k | 67k | 275k | **353k** |
| ✅ K10 implementer | 🔵 sonnet | 16:12:46 | 16:16:46 | 4m00s | 0k | 2k | 44k | 216k | **263k** |
| ✅ integrate Waves | 🟢 haiku | 16:18:45 | 16:18:53 | 0m08s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K11 implementer | 🔵 sonnet | 16:18:55 | 16:27:28 | 8m33s | 0k | 7k | 64k | 258k | **329k** |
| ✅ K12 implementer | 🔵 sonnet | 16:18:55 | 16:25:48 | 6m53s | 0k | 10k | 58k | 241k | **309k** |
| ✅ K13 implementer | 🔵 sonnet | 16:18:56 | 16:23:15 | 4m18s | 0k | 4k | 52k | 237k | **295k** |
| ✅ K14 implementer | 🔵 sonnet | 16:18:57 | 16:24:59 | 6m02s | 0k | 4k | 46k | 272k | **322k** |
| ✅ integrate Waves | 🟢 haiku | 16:27:28 | 16:27:39 | 0m11s | 0k | 0k | 33k | 35k | **68k** |
| ✅ K15 implementer | 🔵 sonnet | 16:27:40 | 16:33:02 | 5m21s | 0k | 11k | 96k | 426k | **534k** |
| ✅ K16 implementer | 🔵 sonnet | 16:27:41 | 16:32:51 | 5m10s | 0k | 8k | 72k | 383k | **464k** |
| ✅ integrate Waves | 🟢 haiku | 16:33:02 | 16:33:11 | 0m08s | 0k | 0k | 32k | 35k | **68k** |
| ✅ K17 implementer | 🔵 sonnet | 16:33:12 | 16:41:43 | 8m31s | 0k | 6k | 62k | 359k | **429k** |
| ✅ K18 doc-writer | 🟢 haiku | 16:33:12 | 16:36:16 | 3m03s | 0k | 39k | 120k | 1.36M | **1.52M** |
| ✅ integrate Waves | 🟢 haiku | 16:41:44 | 16:41:51 | 0m07s | 0k | 0k | 33k | 35k | **69k** |
| ✅ integrator Waves | 🔵 sonnet | 16:41:52 | 16:42:43 | 0m50s | 0k | 3k | 60k | 401k | **466k** |
| ✅ K19 doc-writer | 🟢 haiku | 16:42:43 | 16:43:30 | 0m46s | 0k | 7k | 69k | 549k | **626k** |
| ✅ integrate Waves | 🟢 haiku | 16:43:31 | 16:43:37 | 0m06s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 16:43:37 | 17:00:54 | 17m16s | 0k | 0k | 62k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 17:00:54 | 17:01:10 | 0m16s | 0k | 4k | 36k | 35k | **77k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 17:01:11 | 17:02:00 | 0m48s | 0k | 1k | 48k | 139k | **189k** |
| ✅ integrate Verify | 🟢 haiku | 17:02:03 | 17:02:10 | 0m06s | 0k | 0k | 33k | 35k | **68k** |
| ✅ verifier round 2 | 🟢 haiku | 17:02:10 | 17:19:37 | 17m27s | 0k | 0k | 67k | 4k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 17:19:38 | 17:19:53 | 0m15s | 0k | 4k | 39k | 32k | **76k** |
| ✅ reviewer round 1 | 🟣 opus | 17:19:53 | 17:22:07 | 2m13s | 0k | 12k | 125k | 1.63M | **1.77M** |
| ✅ events T5.19 | 🟢 haiku | 17:22:07 | 17:22:16 | 0m09s | 0k | 1k | 34k | 35k | **72k** |
| ✅ scribe T5.19 | 🟢 haiku | 17:22:16 | 17:22:44 | 0m27s | 0k | 6k | 50k | 126k | **183k** |
| ✅ explainer T5.19 | 🔵 sonnet | 17:22:16 | 17:25:06 | 2m49s | 0k | 31k | 158k | 603k | **793k** |
| ✅ docs check T5.19 1 | 🟢 haiku | 17:25:06 | 17:25:29 | 0m23s | 0k | 0k | 33k | 35k | **68k** |
| ✅ timings T5.19 | 🟢 haiku | 17:25:30 | 17:25:36 | 0m06s | 0k | 0k | 33k | 35k | **69k** |

### 3. ticket-run · 2026-12-24 17:31:27 to 17:49:50 · ⏱️ 18m22s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 17:31:27 | 17:32:08 | 0m40s | 2 |
| Waves | | | not run | 0 |
| Verify | 17:32:08 | 17:49:32 | 17m24s | 2 |
| Review | | | not run | 0 |
| Finish | 17:49:33 | 17:49:50 | 0m17s | 3 |

Tokens of this run: 0k · 11k · 277k · 170k · **459k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.19 | 🟢 haiku | 17:31:27 | 17:31:55 | 0m27s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/1 T5.19 | 🟢 haiku | 17:31:55 | 17:32:08 | 0m12s | 0k | 3k | 34k | 34k | **71k** |
| ✅ verifier round 1 | 🟢 haiku | 17:32:08 | 17:49:21 | 17m13s | 0k | 0k | 70k | 0k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 17:49:22 | 17:49:32 | 0m10s | 0k | 2k | 37k | 31k | **71k** |
| ✅ events T5.19 | 🟢 haiku | 17:49:33 | 17:49:41 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T5.19 1 | 🟢 haiku | 17:49:43 | 17:49:47 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| 🔄 integrator finish T5.19 | 🔵 sonnet | 17:49:48 | 17:49:50 | 0m02s | 0k | 0k | 35k | 0k | **35k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/module/lifecycle/workflow/update/update.py src/hscaffold/module/lifecycle/workflow/preview/preview.py tests/module/lifecycle/workflow/preview/test_preview.py tests/module/lifecycle/workflow/update/update/test_refusal.py | apply() always passes change.preview.pin.name as trusted_name, so when the pin in force is unsigned, a newer unsigned version gets installed under the general 'Write the new pins to the lock?' confirmation, or under --yes, without the person confirming it by name. The approved plan accepts this. Even so, the preview change line should mark an unsigned offered version (for example 'unsigned') so the person sees it before approving, and a test should cover the unsigned-over-unsigned case. |
| src/hscaffold/module/lifecycle/workflow/custom/custom.py tests/module/lifecycle/workflow/custom/custom/test_check.py | check(name) and explain(name) build team.path(name) from the NAME argument without checking it is kebab-case, so a name such as '../x' reads a file outside .hscaffold/workflows/. This only reads, and the name is the person's own command-line input. Refuse a name that is not a pack name before building the path, as new() already does through WorkflowPack.model_validate. |
| src/hscaffold/command/README.md | The README says each workflow command builds the module class 'with the roots of the current folder and the home folder'. WorkflowCommand passes only self._roots().project. Say it uses the project root. |
| src/hscaffold/module/lifecycle/README.md | Remove the doubled blank line added after the errors table, before 'The errors are grouped in ...'. |
