# 🎫 T4.02: Git host adapter interface, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [🔌 I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [📌 REQ-T03-01](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)
- [📌 REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📜 D5 Git hosts of the first release](../../specs/06-decisions/product/d5-git-hosts-of-the-first-release.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-11 20:48 | Plan written: 12 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 21:02 | Plan fixed: 12 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 21:09 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-11 22:55 | Integrate (Waves) | runner | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-11 22:55 | Wave 1: 6 of 6 tasks done | workers | ✅ |
| 2026-12-11 22:55 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-11 22:55 | Wave 2: 1 of 1 tasks done | workers | ✅ |
| 2026-12-11 22:55 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-11 22:55 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-11 22:55 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-11 22:55 | Wave 5: 2 blocking file(s) sent to their owners: tests/adapters/git/test_git_host.py, tests/contracts/git_hosts/fakes/fake_git_host.py | workers | 🔁 |
| 2026-12-11 22:55 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-11 22:55 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-11 22:55 | Verify 1 | verifier | ❌ 6 failures |
| 2026-12-11 22:55 | Integrate (Verify) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-11 22:55 | Verify 2 | verifier | ❌ 4 failures |
| 2026-12-11 22:55 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-11 22:55 | Verify 3 | verifier | ❌ 1 failures |
| 2026-12-11 22:55 | Stopped: checks failing. Open: pytest tests: > return exception_class("claude-code", self.CAUSE, self.ACTION) # type: ignore[call-arg] ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ E TypeError: SEGitHostError.__init__() missing 1 required positional argument: 'action' tests/ex | workflow | ❌ |
| 2026-12-11 22:55 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T4.02 continues it | workflow | ⚠️ |
| 2026-12-11 22:59 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-11 22:59 | Stopped: checks failing. Open: pytest tests: > return exception_class("claude-code", self.CAUSE, self.ACTION) # type: ignore[call-arg] ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ E TypeError: SEGitHostError.__init__() missing 1 required positional argument: 'action' tests/e | workflow | ❌ |
| 2026-12-11 22:59 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T4.02 continues it | workflow | ⚠️ |
| 2026-12-11 23:07 | Verify 1 | verifier | ✅ passed |
| 2026-12-11 23:07 | Review 1 (full) | reviewer | ✅ 0 blocking, 5 follow-ups |
| 2026-12-11 23:07 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-11 23:21 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-11 23:21 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T4.02` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-11 20:16:48 |
| 🕒 Last activity | 2026-12-11 23:38:24 |
| ⏱️ **Overall ticket time** (first start to last activity) | **3h21m35s** |
| 🤖 Time with agents working (sum of runs) | 2h32m23s |
| ⏸️ Time between runs (approvals, fixes) | 49m12s |
| 🔁 Workflow runs | 5 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **22.30M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 31k · 112k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 257k | 2.00M | 3.68M | **5.93M** |
| 🔵 sonnet | 0k | 232k | 1.27M | 10.58M | **12.09M** |
| 🟣 opus | 0k | 192k | 376k | 3.72M | **4.29M** |
| **All models** | 0k | 683k | 3.64M | 17.98M | **22.30M** |

### 1. ticket-plan · 2026-12-11 20:16:48 to 21:02:10 · ⏱️ 45m21s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:16:48 | 20:19:32 | 2m43s | 2 |
| Check | 20:19:32 | 20:31:23 | 11m51s | 2 |
| Plan | 20:31:24 | 20:43:25 | 12m01s | 1 |
| Write | 20:43:25 | 21:02:10 | 18m44s | 5 |

Tokens of this run: 0k · 358k · 854k · 4.05M · **5.26M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T4.02 | 🟢 haiku | 20:16:48 | 20:17:54 | 1m05s | 0k | 0k | 30k | 32k | **62k** |
| ✅ ticket-writer T4.02 | 🔵 sonnet | 20:17:54 | 20:19:32 | 1m37s | 0k | 7k | 78k | 514k | **601k** |
| ✅ check TICKET.md T4.02 | 🟢 haiku | 20:19:32 | 20:29:32 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ check TICKET.md T4.02 | 🟢 haiku | 20:29:32 | 20:31:23 | 1m51s | 0k | 0k | 30k | 32k | **63k** |
| ✅ planner T4.02 | 🟣 opus | 20:31:24 | 20:43:25 | 12m01s | 0k | 97k | 145k | 2.18M | **2.42M** |
| ✅ scribe T4.02 | 🟢 haiku | 20:43:25 | 20:48:01 | 4m35s | 0k | 81k | 194k | 433k | **709k** |
| ✅ check PLAN.md T4.02 | 🟢 haiku | 20:48:02 | 20:48:35 | 0m33s | 0k | 1k | 31k | 33k | **66k** |
| ✅ planner fix T4.02 | 🟣 opus | 20:48:36 | 20:57:45 | 9m08s | 0k | 81k | 112k | 234k | **428k** |
| ✅ scribe fix T4.02 | 🟢 haiku | 20:57:45 | 21:01:57 | 4m11s | 0k | 86k | 198k | 555k | **840k** |
| ✅ check PLAN.md fix T4.02 | 🟢 haiku | 21:01:57 | 21:02:10 | 0m12s | 0k | 1k | 31k | 33k | **66k** |

### 2. ticket-run · 2026-12-11 21:46:25 to 22:55:32 · ⏱️ 1h09m07s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 21:46:25 | 21:51:03 | 4m38s | 4 |
| Waves | 21:51:03 | 22:42:48 | 51m44s | 23 |
| Verify | 22:42:48 | 22:55:22 | 12m33s | 10 |
| Review | | | not run | 0 |
| Finish | 22:55:22 | 22:55:32 | 0m09s | 1 |

Tokens of this run: 0k · 253k · 1.70M · 11.18M · **13.14M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.02 | 🟢 haiku | 21:46:25 | 21:48:15 | 1m50s | 0k | 1k | 33k | 34k | **70k** |
| ✅ outline 1/3 T4.02 | 🟢 haiku | 21:48:16 | 21:51:02 | 2m46s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 2/3 T4.02 | 🟢 haiku | 21:48:16 | 21:51:03 | 2m47s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 3/3 T4.02 | 🟢 haiku | 21:48:16 | 21:51:03 | 2m47s | 0k | 1k | 32k | 33k | **68k** |
| ✅ K01 test-writer | 🔵 sonnet | 21:51:03 | 21:52:37 | 1m33s | 0k | 6k | 43k | 259k | **309k** |
| ✅ K02 test-writer | 🔵 sonnet | 21:51:03 | 21:53:16 | 2m12s | 0k | 13k | 51k | 325k | **390k** |
| ✅ K03 test-writer | 🔵 sonnet | 21:51:04 | 21:53:24 | 2m20s | 0k | 15k | 53k | 382k | **451k** |
| ✅ K04 test-writer | 🔵 sonnet | 21:51:04 | 21:53:09 | 2m05s | 0k | 16k | 53k | 335k | **405k** |
| ✅ K05 test-writer | 🔵 sonnet | 21:51:04 | 21:54:38 | 3m33s | 0k | 26k | 79k | 969k | **1.08M** |
| ✅ K06 test-writer | 🔵 sonnet | 21:51:04 | 21:55:18 | 4m14s | 0k | 16k | 60k | 520k | **597k** |
| ✅ integrate Waves | 🟢 haiku | 21:55:25 | 21:55:32 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K07 implementer | 🔵 sonnet | 21:55:32 | 21:56:48 | 1m15s | 0k | 4k | 40k | 299k | **344k** |
| ✅ integrate Waves | 🟢 haiku | 21:57:10 | 22:00:08 | 2m58s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K08 implementer | 🔵 sonnet | 22:00:09 | 22:02:07 | 1m58s | 0k | 14k | 60k | 506k | **580k** |
| ✅ K09 implementer | 🔵 sonnet | 22:00:09 | 22:02:16 | 2m06s | 0k | 15k | 59k | 583k | **658k** |
| ✅ integrate Waves | 🟢 haiku | 22:08:52 | 22:11:36 | 2m44s | 0k | 0k | 32k | 34k | **68k** |
| ❌ K10 implementer | 🔵 sonnet | 22:11:36 | 22:14:40 | 3m03s | 0k | 22k | 71k | 1.65M | **1.74M** |
| ✅ K10 implementer | 🔵 sonnet | 22:18:41 | 22:20:54 | 2m13s | 0k | 13k | 61k | 753k | **828k** |
| ✅ integrate Waves | 🟢 haiku | 22:22:19 | 22:25:27 | 3m07s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K11 implementer | 🔵 sonnet | 22:25:28 | 22:28:28 | 3m00s | 0k | 23k | 76k | 998k | **1.10M** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 22:28:54 | 22:29:06 | 0m12s | 0k | 0k | 34k | 117k | **153k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 22:28:54 | 22:29:07 | 0m13s | 0k | 1k | 37k | 82k | **120k** |
| ✅ integrate Waves | 🟢 haiku | 22:35:26 | 22:35:31 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K11 implementer | 🔵 sonnet | 22:35:32 | 22:38:04 | 2m31s | 0k | 15k | 66k | 956k | **1.04M** |
| ✅ integrate Waves | 🟢 haiku | 22:38:59 | 22:41:00 | 2m01s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K12 doc-writer | 🟢 haiku | 22:41:01 | 22:42:29 | 1m28s | 0k | 18k | 82k | 822k | **923k** |
| ✅ integrate Waves | 🟢 haiku | 22:42:29 | 22:42:48 | 0m18s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 22:42:48 | 22:45:55 | 3m06s | 0k | 1k | 37k | 75k | **114k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 22:45:55 | 22:48:30 | 2m34s | 0k | 1k | 39k | 171k | **212k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 22:45:55 | 22:48:32 | 2m36s | 0k | 2k | 37k | 246k | **286k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 22:45:56 | 22:48:03 | 2m07s | 0k | 0k | 34k | 79k | **114k** |
| ✅ integrate Verify | 🟢 haiku | 22:48:32 | 22:48:39 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 22:48:39 | 22:51:48 | 3m08s | 0k | 4k | 35k | 75k | **115k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 22:51:48 | 22:52:10 | 0m21s | 0k | 1k | 45k | 189k | **237k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 22:51:48 | 22:52:11 | 0m23s | 0k | 2k | 42k | 224k | **269k** |
| ✅ integrate Verify | 🟢 haiku | 22:52:12 | 22:52:18 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 3 | 🟢 haiku | 22:52:18 | 22:55:22 | 3m03s | 0k | 1k | 33k | 75k | **110k** |
| ✅ events T4.02 | 🟢 haiku | 22:55:22 | 22:55:32 | 0m09s | 0k | 2k | 35k | 35k | **73k** |

### 3. ticket-run · 2026-12-11 22:56:03 to 22:59:45 · ⏱️ 3m42s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 22:56:03 | 22:56:27 | 0m23s | 4 |
| Waves | | | not run | 0 |
| Verify | 22:56:27 | 22:59:39 | 3m12s | 1 |
| Review | | | not run | 0 |
| Finish | 22:59:39 | 22:59:45 | 0m06s | 1 |

Tokens of this run: 0k · 8k · 193k · 240k · **442k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.02 | 🟢 haiku | 22:56:03 | 22:56:19 | 0m16s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 1/3 T4.02 | 🟢 haiku | 22:56:20 | 22:56:26 | 0m06s | 0k | 1k | 31k | 33k | **65k** |
| ✅ outline 2/3 T4.02 | 🟢 haiku | 22:56:20 | 22:56:26 | 0m06s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 3/3 T4.02 | 🟢 haiku | 22:56:20 | 22:56:27 | 0m07s | 0k | 1k | 32k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 22:56:27 | 22:59:39 | 3m12s | 0k | 1k | 32k | 73k | **106k** |
| ✅ events T4.02 | 🟢 haiku | 22:59:39 | 22:59:45 | 0m06s | 0k | 1k | 32k | 33k | **67k** |

### 4. ticket-run · 2026-12-11 23:00:43 to 23:09:04 · ⏱️ 8m20s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 23:00:43 | 23:01:11 | 0m27s | 4 |
| Waves | | | not run | 0 |
| Verify | 23:01:12 | 23:05:46 | 4m33s | 2 |
| Review | 23:05:46 | 23:07:49 | 2m03s | 1 |
| Finish | 23:07:49 | 23:09:04 | 1m14s | 5 |

Tokens of this run: 0k · 44k · 527k · 2.07M · **2.65M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.02 | 🟢 haiku | 23:00:43 | 23:01:03 | 0m19s | 0k | 3k | 35k | 32k | **72k** |
| ✅ outline 1/3 T4.02 | 🟢 haiku | 23:01:03 | 23:01:11 | 0m07s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 2/3 T4.02 | 🟢 haiku | 23:01:03 | 23:01:10 | 0m06s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 3/3 T4.02 | 🟢 haiku | 23:01:03 | 23:01:11 | 0m07s | 0k | 1k | 32k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 23:01:12 | 23:05:27 | 4m14s | 0k | 0k | 34k | 70k | **105k** |
| ✅ verdict page 0 | 🟢 haiku | 23:05:27 | 23:05:46 | 0m18s | 0k | 5k | 36k | 33k | **75k** |
| ✅ reviewer round 1 | 🟣 opus | 23:05:46 | 23:07:49 | 2m03s | 0k | 13k | 119k | 1.30M | **1.43M** |
| ✅ events T4.02 | 🟢 haiku | 23:07:49 | 23:07:54 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ scribe T4.02 | 🟢 haiku | 23:07:54 | 23:08:19 | 0m24s | 0k | 5k | 45k | 170k | **221k** |
| ✅ explainer T4.02 | 🔵 sonnet | 23:07:54 | 23:08:55 | 1m00s | 0k | 9k | 68k | 267k | **345k** |
| ✅ docs check T4.02 1 | 🟢 haiku | 23:08:55 | 23:08:59 | 0m04s | 0k | 0k | 31k | 33k | **64k** |
| ✅ timings T4.02 | 🟢 haiku | 23:09:00 | 23:09:04 | 0m04s | 0k | 0k | 31k | 33k | **64k** |

### 5. ticket-run · 2026-12-11 23:12:32 to 23:38:24 · ⏱️ 25m52s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 23:12:32 | 23:14:43 | 2m10s | 4 |
| Waves | | | not run | 0 |
| Verify | 23:14:43 | 23:21:00 | 6m16s | 2 |
| Review | | | not run | 0 |
| Finish | 23:21:00 | 23:38:24 | 17m24s | 3 |

Tokens of this run: 0k · 17k · 365k · 430k · **813k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T4.02 | 🟢 haiku | 23:12:32 | 23:12:53 | 0m20s | 0k | 3k | 34k | 34k | **72k** |
| ✅ outline 1/3 T4.02 | 🟢 haiku | 23:12:53 | 23:14:40 | 1m47s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 2/3 T4.02 | 🟢 haiku | 23:12:53 | 23:14:39 | 1m46s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 3/3 T4.02 | 🟢 haiku | 23:12:53 | 23:14:43 | 1m49s | 0k | 2k | 32k | 33k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 23:14:43 | 23:20:41 | 5m57s | 0k | 0k | 63k | 42k | **106k** |
| ✅ verdict page 0 | 🟢 haiku | 23:20:41 | 23:21:00 | 0m18s | 0k | 5k | 36k | 33k | **75k** |
| ✅ events T4.02 | 🟢 haiku | 23:21:00 | 23:21:05 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ docs check T4.02 1 | 🟢 haiku | 23:21:06 | 23:21:10 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ integrator finish T4.02 | 🔵 sonnet | 23:21:10 | 23:38:24 | 17m13s | 0k | 1k | 72k | 153k | **226k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/adapters/git/git_host.py tests/adapters/git/test_git_host.py | check_branch (around line 250) compares only `branch.strip()` with the configured main and development branches. A long-lived branch written another way, such as `refs/heads/main` or `origin/develop`, gets past the guard for every caller. Before matching, strip a leading `refs/heads/` (and a remote prefix, if the adapters accept one), and add parametrised cases to the long-lived-branch tests. No adapter calls push_branch yet, so nothing is exposed today. It must be fixed by T4.03 at the latest. |
| tests/contracts/git_hosts/test_git_host_registration.py | The entry-point test runs only check_operations and check_reserved on the loaded class. It still holds today: the loaded class `is FakeGitHost`, and conftest runs the whole suite on that class. To make AC2 direct, run all seven GitHostContract checks (version, description, degradations, marked apart, idempotent pull request too) on the class the registry returns. |
| src/hscaffold/adapters/git/README.md src/hscaffold/models/README.md | adapters/git/README.md is still the T0.01 stub ('Filled from P4 on'). It does not mention GitHostAdapter, HostResolver, the reserved operations or the long-lived-branch guard, and it lacks the root README's shape and a Mermaid diagram. The tree in models/README.md does not list git_adapters/. The approved plan left both to integration as container folders, so this does not hold the merge. Write the prose at integration or in T4.03. |
| tests/contracts/git_hosts/git_host_contract.py | The contract checks degradations only for operations mapped to a capability. milestones, close_milestone, list_branches and create_release are never asserted to degrade. The spec's 'a token never appears in an answer, a log line or an error' check is also missing. Add both when the credential store (T4.01) and the first real adapter (T4.03) land. |
| src/hscaffold/adapters/git/host_resolver.py | HostResolver uses `config.git.host.value`, and git.host is the closed GitHost enum of I-T01-02. A third-party host such as Azure DevOps or Gitea, registered by entry point, can be found by the registry but cannot be named in harness.yaml. Record this against I-T01-02 or Q-pages. The fix belongs to the config schema, not to this ticket. |
