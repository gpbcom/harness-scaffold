# 🎫 T3.14: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)
- [📌 REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📜 D34 Bootstrap harness copied from the source project](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-11 20:48 | Plan written: 13 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 20:55 | Plan fixed: 13 tasks, 3 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-11 21:08 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-11 21:24 | No task owned tests/harness/wiring/test_ticket_workflows.py: given to K01 | test-writer | ➕ added |
| 2026-12-11 21:24 | No task owned tests/harness/worker_record/test_worker_record.py: given to K01 | test-writer | ➕ added |
| 2026-12-11 21:31 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-11 21:31 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-11 21:31 | Wave 2: 1 blocking file(s) sent to their owners: tests/harness/plan_paths/globs/test_plan_file_globs.py | workers | 🔁 |
| 2026-12-11 21:31 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-11 21:31 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-11 21:31 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-11 21:31 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-11 21:31 | Wave 3: 3 of 3 tasks done | workers | ✅ |
| 2026-12-11 21:31 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-11 21:31 | Verify: tests/harness/worker_record/test_worker_record.py blocked FIX-K01+K02+K03+K04+K05+K06+K07+K08 and no task owned it: given to FIX-K01+K02+K03+K04+K05+K06+K07+K08, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-11 21:31 | Verify: tests/harness/wiring/test_ticket_workflows.py blocked FIX-K01+K02+K03+K04+K05+K06+K07+K08 and no task owned it: given to FIX-K01+K02+K03+K04+K05+K06+K07+K08, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-11 21:31 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-11 21:31 | Verify 2 | verifier | ✅ passed |
| 2026-12-11 21:31 | Review 1 (full) | reviewer | ✅ 0 blocking, 6 follow-ups |
| 2026-12-11 21:31 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-11 21:38 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-11 21:38 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `.claude/workflows/ticket-run.js`, `tests/harness/workflows/routing/test_routing_cases.py` | `routeBlocker` decides that a path is the task's own only through `globCovers`, then removes the blocked task from `ownersOf`. `ownersOf` also matches by `x.startsWith(dir)`, `endsWith` and `pythonFileOf`. So a blocker that names a folder above the task's own files (for example `src/a` when the task lists `src/a/b.py`) used to be owned by the task itself. Now it is classed as unowned, and `unownedBlockers` stops the wave for a plan change. Treat a path as own when `ownersOf(path)` includes `by.id`, and add a routing case for it. |
| `.claude/workflows/ticket-run.js`, `.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py`, `tests/harness/plan_paths/globs/glob-readings.json` | `expandBraces` (JS) and `PlanFileGlobs.expand` (Python) give different results for malformed entries that the shared fixture does not hold. `a{b/{c,d}` stays as written in JS but becomes `['a{b/c','a{b/d']` in Python. `{x{a,b}}` stays as written in JS but becomes `['{xa}','{xb}']` in Python. Pick one reading, align the other, and add both entries to `glob-readings.json` so that both test suites check them. |
| `.claude/workflows/ticket-run.js`, `tests/harness/workflows/retries/test_end_causes.py` | In `endCauseOf`, the pattern `/max[_ ]?turns\|turn/i` also matches `return`, `returned` and `turnover`. A string reply such as "could not return a result, context too long" is then reported as a turn limit. Anchor the pattern (`/max[_ ]?turns\|\bturns?\b/i`), test the context pattern first, and add a parametrised case. |
| `.claude/scripts/bootstrap_harness/team/team_record.py`, `tests/harness/worker_record/test_worker_record.py`, `tests/harness/wiring/test_ticket_workflows.py` | Two existing tests were edited. In `test_ticket_workflows` the edit only follows the source text of `laterOnly`, and the behaviour is still tested. In `test_worker_record` the edit records a real widening: `TeamRecord.owner_of`, which the `ownership_guard` write hook uses, now lets an entry with no trailing slash own the paths below it, and globs too. AC 1 requires this so that both readings agree, and the mode is dormant in this repository, but the person should confirm this exception to AC 9 and record it in `IMPLEMENTATION.md`. |
| `.claude/workflows/ticket-run.js`, `tests/harness/workflows/routing/test_blocker_owners.py` | The wave retry routes with `w - 1`, so a problem whose owner is in the current wave goes to `waiting`. That owner has already run, so the problem is delivered only if the owner runs again, and the "not sent" log line appears only when nothing at all was sent. Log the problems that stay in `waiting` when the run ends, or send same-wave problems after the integration, and test it. This is no regression: today they are dropped. |
| `.claude/workflows/ticket-run.js`, `tests/harness/workflows/retries/test_unfinished_wave_tasks.py` | `askOnce` returns the cause even when the retry succeeds. A first empty reply followed by a `blocked` reply is therefore retried again by the wave's TKT-19 retry, which runs `askOnce` again, so one task can make up to four agent calls. Either drop the second empty-reply retry inside the wave's retry run, or record this case as an accepted exception to the measure. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T3.14` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-11 20:16:48 |
| 🕒 Last activity | 2026-12-11 21:40:40 |
| ⏱️ **Overall ticket time** (first start to last activity) | **1h23m52s** |
| 🤖 Time with agents working (sum of runs) | 1h04m01s |
| ⏸️ Time between runs (approvals, fixes) | 19m50s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **13.93M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 33k · 74k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 121k | 1.13M | 1.60M | **2.86M** |
| 🔵 sonnet | 0k | 107k | 945k | 5.40M | **6.45M** |
| 🟣 opus | 0k | 132k | 331k | 4.15M | **4.62M** |
| **All models** | 0k | 360k | 2.41M | 11.16M | **13.93M** |

### 1. ticket-plan · 2026-12-11 20:16:48 to 20:55:20 · ⏱️ 38m31s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:16:48 | 20:22:28 | 5m39s | 2 |
| Check | 20:22:28 | 20:22:56 | 0m27s | 1 |
| Plan | 20:22:57 | 20:45:28 | 22m30s | 2 |
| Write | 20:45:28 | 20:55:20 | 9m51s | 5 |

Tokens of this run: 0k · 213k · 655k · 3.65M · **4.52M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T3.14 | 🟢 haiku | 20:16:48 | 20:18:54 | 2m05s | 0k | 0k | 30k | 32k | **62k** |
| ✅ ticket-writer T3.14 | 🔵 sonnet | 20:18:54 | 20:22:28 | 3m33s | 0k | 6k | 64k | 292k | **362k** |
| ✅ check TICKET.md T3.14 | 🟢 haiku | 20:22:28 | 20:22:56 | 0m27s | 0k | 0k | 31k | 66k | **98k** |
| ✅ planner T3.14 | 🟣 opus | 20:22:57 | 20:32:57 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ planner T3.14 | 🟣 opus | 20:32:57 | 20:45:28 | 12m30s | 0k | 68k | 154k | 2.64M | **2.86M** |
| ✅ scribe T3.14 | 🟢 haiku | 20:45:28 | 20:47:57 | 2m29s | 0k | 43k | 115k | 156k | **316k** |
| ✅ check PLAN.md T3.14 | 🟢 haiku | 20:47:58 | 20:48:06 | 0m07s | 0k | 1k | 31k | 33k | **66k** |
| ✅ planner fix T3.14 | 🟣 opus | 20:48:06 | 20:52:49 | 4m42s | 0k | 44k | 75k | 238k | **357k** |
| ✅ scribe fix T3.14 | 🟢 haiku | 20:52:49 | 20:55:08 | 2m18s | 0k | 46k | 120k | 158k | **325k** |
| ✅ check PLAN.md fix T3.14 | 🟢 haiku | 20:55:08 | 20:55:20 | 0m11s | 0k | 1k | 31k | 33k | **66k** |

### 2. ticket-run · 2026-12-11 21:13:22 to 21:33:17 · ⏱️ 19m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 21:13:22 | 21:13:43 | 0m21s | 4 |
| Waves | 21:13:44 | 21:21:08 | 7m24s | 19 |
| Verify | 21:21:09 | 21:28:44 | 7m34s | 6 |
| Review | 21:28:45 | 21:31:48 | 3m03s | 1 |
| Finish | 21:31:48 | 21:33:17 | 1m29s | 5 |

Tokens of this run: 0k · 140k · 1.49M · 7.18M · **8.81M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.14 | 🟢 haiku | 21:13:22 | 21:13:37 | 0m15s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 1/3 T3.14 | 🟢 haiku | 21:13:37 | 21:13:43 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 2/3 T3.14 | 🟢 haiku | 21:13:37 | 21:13:43 | 0m05s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 3/3 T3.14 | 🟢 haiku | 21:13:37 | 21:13:43 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K01 test-writer | 🔵 sonnet | 21:13:44 | 21:14:56 | 1m12s | 0k | 5k | 39k | 211k | **257k** |
| ✅ K02 test-writer | 🔵 sonnet | 21:13:44 | 21:14:50 | 1m05s | 0k | 3k | 42k | 257k | **302k** |
| ✅ K03 test-writer | 🔵 sonnet | 21:13:44 | 21:15:28 | 1m44s | 0k | 8k | 48k | 327k | **384k** |
| ✅ K04 test-writer | 🔵 sonnet | 21:13:44 | 21:14:55 | 1m10s | 0k | 8k | 57k | 427k | **493k** |
| ✅ K05 test-writer | 🔵 sonnet | 21:13:44 | 21:15:43 | 1m58s | 0k | 6k | 48k | 419k | **473k** |
| ✅ K06 test-writer | 🔵 sonnet | 21:13:44 | 21:15:48 | 2m03s | 0k | 4k | 44k | 265k | **314k** |
| ✅ K07 test-writer | 🔵 sonnet | 21:13:44 | 21:15:50 | 2m05s | 0k | 3k | 39k | 205k | **248k** |
| ✅ K08 test-writer | 🔵 sonnet | 21:13:45 | 21:15:56 | 2m11s | 0k | 4k | 42k | 348k | **394k** |
| ✅ integrate Waves | 🟢 haiku | 21:15:57 | 21:16:03 | 0m06s | 0k | 0k | 31k | 33k | **65k** |
| ❌ K09 implementer | 🔵 sonnet | 21:16:03 | 21:17:09 | 1m06s | 0k | 5k | 43k | 210k | **259k** |
| ✅ K12 implementer | 🔵 sonnet | 21:16:04 | 21:18:27 | 2m23s | 0k | 20k | 72k | 516k | **610k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 21:18:28 | 21:18:47 | 0m19s | 0k | 1k | 36k | 162k | **199k** |
| ✅ integrate Waves | 🟢 haiku | 21:18:47 | 21:18:58 | 0m10s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K09 implementer | 🔵 sonnet | 21:18:59 | 21:19:54 | 0m55s | 0k | 1k | 39k | 207k | **248k** |
| ✅ integrate Waves | 🟢 haiku | 21:20:04 | 21:20:11 | 0m06s | 0k | 0k | 32k | 68k | **101k** |
| ✅ K10 implementer | 🔵 sonnet | 21:20:13 | 21:20:47 | 0m33s | 0k | 2k | 42k | 171k | **216k** |
| ✅ K11 implementer | 🔵 sonnet | 21:20:13 | 21:20:51 | 0m38s | 0k | 2k | 40k | 167k | **210k** |
| ✅ K13 implementer | 🔵 sonnet | 21:20:13 | 21:20:59 | 0m45s | 0k | 4k | 56k | 350k | **411k** |
| ✅ integrate Waves | 🟢 haiku | 21:21:02 | 21:21:08 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 21:21:09 | 21:24:21 | 3m12s | 0k | 0k | 35k | 72k | **108k** |
| ❌ FIX-K01+K02+K03+K04+K05+K06+K07+K08 test-writer (fix) | 🔵 sonnet | 21:24:21 | 21:24:55 | 0m33s | 0k | 2k | 45k | 303k | **351k** |
| ✅ adopt Verify | 🟢 haiku | 21:24:55 | 21:25:01 | 0m05s | 0k | 0k | 32k | 69k | **102k** |
| ✅ FIX-K01+K02+K03+K04+K05+K06+K07+K08 test-writer (fix) | 🔵 sonnet | 21:25:02 | 21:25:34 | 0m31s | 0k | 2k | 40k | 249k | **292k** |
| ✅ integrate Verify | 🟢 haiku | 21:25:35 | 21:25:40 | 0m04s | 0k | 0k | 32k | 34k | **66k** |
| ✅ verifier round 2 | 🟢 haiku | 21:25:40 | 21:28:44 | 3m03s | 0k | 0k | 32k | 74k | **107k** |
| ✅ reviewer round 1 | 🟣 opus | 21:28:45 | 21:31:48 | 3m03s | 0k | 19k | 101k | 1.27M | **1.39M** |
| ✅ events T3.14 | 🟢 haiku | 21:31:48 | 21:31:56 | 0m07s | 0k | 2k | 34k | 34k | **71k** |
| ✅ scribe T3.14 | 🟢 haiku | 21:31:56 | 21:32:28 | 0m31s | 0k | 7k | 53k | 182k | **244k** |
| ✅ explainer T3.14 | 🔵 sonnet | 21:31:56 | 21:33:08 | 1m12s | 0k | 12k | 68k | 266k | **346k** |
| ✅ docs check T3.14 1 | 🟢 haiku | 21:33:08 | 21:33:12 | 0m03s | 0k | 0k | 31k | 34k | **66k** |
| ✅ timings T3.14 | 🟢 haiku | 21:33:13 | 21:33:17 | 0m04s | 0k | 0k | 32k | 34k | **66k** |

### 3. ticket-run · 2026-12-11 21:35:06 to 21:40:40 · ⏱️ 5m34s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 21:35:06 | 21:35:29 | 0m23s | 4 |
| Waves | | | not run | 0 |
| Verify | 21:35:29 | 21:38:38 | 3m08s | 1 |
| Review | | | not run | 0 |
| Finish | 21:38:39 | 21:40:40 | 2m01s | 3 |

Tokens of this run: 0k · 7k · 264k · 324k · **595k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.14 | 🟢 haiku | 21:35:06 | 21:35:22 | 0m16s | 0k | 2k | 34k | 35k | **72k** |
| ✅ outline 1/3 T3.14 | 🟢 haiku | 21:35:22 | 21:35:27 | 0m05s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T3.14 | 🟢 haiku | 21:35:22 | 21:35:28 | 0m05s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 3/3 T3.14 | 🟢 haiku | 21:35:22 | 21:35:29 | 0m06s | 0k | 1k | 32k | 34k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 21:35:29 | 21:38:38 | 3m08s | 0k | 0k | 32k | 75k | **109k** |
| ✅ events T3.14 | 🟢 haiku | 21:38:39 | 21:38:43 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T3.14 1 | 🟢 haiku | 21:38:44 | 21:38:48 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ integrator finish T3.14 | 🔵 sonnet | 21:38:49 | 21:40:40 | 1m51s | 0k | 0k | 32k | 40k | **73k** |
<!-- /timings -->
