# 🎫 T5.27: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Architecture](../../technical/architecture.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-25 14:27 | Plan written: 17 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-25 15:52 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-28 09:17 | Integrate (Waves) | runner | ✅ 12 integrated, 0 blocked, not committed |
| 2026-12-28 09:17 | Wave 1: 12 of 12 tasks done | workers | ✅ |
| 2026-12-28 09:17 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-28 09:17 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-28 09:17 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-28 09:17 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-28 09:17 | Wave 4: tests/layout/documentation/test_site.py blocks K16, but tests/layout/documentation/test_site.py is unchanged from the ticket's base and uv run pytest "tests/layout/documentation/test_site.py" -q -n 2 passes in its home: not given, K16 retried once (TKT-19) | workflow | 🔎 |
| 2026-12-28 09:17 | Wave 4: 0 of 1 tasks done | workers | ❌ |
| 2026-12-28 09:17 | Stopped in wave 4: K16 not done | workflow | ❌ |
| 2026-12-28 09:18 | Plan change: K16 also owns tests/layout/documentation/test_site.py and adds technical/parity.md to its TECHNICAL_PAGES, as the page joins the mkdocs navigation | 👤 person | 🟢 |
| 2026-12-28 10:24 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-28 10:24 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-28 10:24 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-28 10:24 | Verify 1 (1 not applicable) | verifier | ❌ 3 failures |
| 2026-12-28 10:24 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-28 10:24 | Verify 2 (1 not applicable) | verifier | ✅ passed |
| 2026-12-28 10:24 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 3 follow-ups |
| 2026-12-28 10:24 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-28 10:24 | Stopped: checks failing. Open: pytest tests/command/qa/test_doctor.py: FAILED tests/command/qa/test_doctor.py::TestQaDoctorCommand::test_doctor_exits_one_when_the_allowlist_is_closed - assert 0 == 1 | workflow | ❌ |
| 2026-12-28 10:24 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T5.27 continues it | workflow | ⚠️ |
| 2026-12-28 10:46 | Verify 1 (1 not applicable) | verifier | ✅ passed |
| 2026-12-28 10:46 | Review continued: 2 blocking finding(s) of the previous run to confirm | reviewer | 🔁 |
| 2026-12-28 10:46 | Review 1 (confirm fixes) | reviewer | ✅ 0 blocking, 2 follow-ups |
| 2026-12-28 10:46 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-28 11:10 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-28 11:10 | Verify 1 (1 not applicable) | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `tests/e2e/README.md` | The links of the new parity sections are relative to tests/e2e/ but leave out parity/: check/test_check.py, check/test_hold.py, check/test_repository.py, check/check.py and check/verdict.py all point to tests/e2e/check/..., which does not exist. Write parity/check/... instead. Also, the criterion 1 row should point to TestParityRepository, which asserts missing() == [] on the real page. |
| `docs/technical/parity.md`, `tests/e2e/parity/check/test_repository.py` | The page says 'A row is therefore never reported as carried while one of its tests still fails', but nothing enforces that. TestParityRepository only reads the decorators of the single test a row names, and K16 applied the any-xfail rule in an uncommitted generator. Add a check that no xfail test whose docstring names an item sits behind a carried row, or reword the sentence. Also, 'TKT-1 to TKT-36 of .claude/rules/tickets.md' should say docs/harness/rules/tkt-<n>.md, which is what BootstrapInventory reads. |
| `tests/e2e/parity/hook/test_convention.py`, `tests/e2e/parity/hook/test_enforcer.py` | Some failing-row tests only check that a command name is in the catalogue (for example test_the_engine_has_a_command_that_rewrites_the_documents_of_moved_paths and test_the_engine_has_a_command_that_records_the_lessons). When the engine adds such a command they will XPASS, and the row could become carried on an existence-only test. Give them a behaviour assertion on a sample project before they are carried. |
| `docs/technical/parity.md` | The fix changes the Engine feature column: a carried row names the `src/` class its test runs, in backticks, and a failing row names the missing feature in prose. 'The checklist' (lines 51-52) does not say this yet, so add one sentence. Line 37 is also one very long line, unlike the rest of the page; wrap it at 120 characters. Owner: K16. |
| `tests/e2e/README.md`, `docs/technical/parity.md`, `tests/e2e/parity/hook/test_convention.py`, `tests/e2e/parity/hook/test_enforcer.py` | These still stand and do not hold the merge. In the README, the check/... links leave out parity/. On the page, either add a check for the claim that a row is 'never carried while one of its tests fails', or reword it. The xfail tests for the rewrite command and the lessons command only test that the command exists: give them an assertion about what it does before their rows become carried. Owners: K17 for the README, K16 for the page and the tests. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T5.27` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-25 14:15:25 |
| 🕒 Last activity | 2026-12-28 11:10:12 |
| ⏱️ **Overall ticket time** (first start to last activity) | **68h54m47s** |
| 🤖 Time with agents working (sum of runs) | 2h01m40s |
| ⏸️ Time between runs (approvals, fixes) | 66h53m07s |
| 🔁 Workflow runs | 5 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **39.02M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 33k · 37k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 171k | 2.06M | 7.69M | **9.92M** |
| 🔵 sonnet | 0k | 338k | 2.42M | 22.03M | **24.79M** |
| 🟣 opus | 0k | 100k | 385k | 3.83M | **4.32M** |
| **All models** | 0k | 610k | 4.87M | 33.55M | **39.02M** |

### 1. ticket-plan · 2026-12-25 14:15:25 to 14:27:26 · ⏱️ 12m01s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 14:15:25 | 14:16:34 | 1m09s | 3 |
| Check | 14:16:35 | 14:16:44 | 0m09s | 1 |
| Plan | 14:16:44 | 14:27:08 | 10m24s | 1 |
| Write | 14:27:08 | 14:27:26 | 0m17s | 2 |

Tokens of this run: 0k · 90k · 445k · 2.09M · **2.63M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T5.27 | 🟢 haiku | 14:15:25 | 14:15:31 | 0m06s | 0k | 0k | 32k | 35k | **68k** |
| ✅ claim T5.27 | 🟢 haiku | 14:15:32 | 14:15:38 | 0m05s | 0k | 0k | 32k | 35k | **68k** |
| ✅ ticket-writer T5.27 | 🔵 sonnet | 14:15:39 | 14:16:34 | 0m55s | 0k | 8k | 102k | 425k | **537k** |
| ✅ check TICKET.md T5.27 | 🟢 haiku | 14:16:35 | 14:16:44 | 0m09s | 0k | 0k | 33k | 35k | **68k** |
| ✅ planner T5.27 | 🟣 opus | 14:16:44 | 14:27:08 | 10m24s | 0k | 78k | 174k | 1.49M | **1.75M** |
| ✅ plan.py write T5.27 | 🟢 haiku | 14:27:08 | 14:27:12 | 0m03s | 0k | 0k | 35k | 31k | **67k** |
| ✅ check PLAN.md T5.27 | 🟢 haiku | 14:27:13 | 14:27:26 | 0m13s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2026-12-28 08:56:04 to 09:17:33 · ⏱️ 21m28s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 08:56:04 | 08:56:40 | 0m36s | 2 |
| Waves | 08:56:41 | 09:17:33 | 20m51s | 21 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 372k · 2.49M · 24.21M · **27.08M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.27 | 🟢 haiku | 08:56:04 | 08:56:30 | 0m26s | 0k | 3k | 38k | 32k | **74k** |
| ✅ outline 1/1 T5.27 | 🟢 haiku | 08:56:30 | 08:56:40 | 0m09s | 0k | 2k | 33k | 34k | **70k** |
| ✅ K01 test-writer | 🔵 sonnet | 08:56:41 | 08:58:51 | 2m09s | 0k | 7k | 50k | 216k | **274k** |
| ✅ K02 test-writer | 🔵 sonnet | 08:56:42 | 08:58:41 | 1m59s | 0k | 6k | 51k | 171k | **229k** |
| ✅ K03 test-writer | 🔵 sonnet | 08:56:42 | 09:00:19 | 3m36s | 0k | 20k | 69k | 571k | **661k** |
| ✅ K04 test-writer | 🔵 sonnet | 08:56:43 | 09:00:46 | 4m03s | 0k | 25k | 186k | 1.38M | **1.59M** |
| ✅ K05 test-writer | 🔵 sonnet | 08:56:43 | 09:03:44 | 7m00s | 0k | 30k | 196k | 2.59M | **2.82M** |
| ✅ K06 test-writer | 🔵 sonnet | 08:56:44 | 09:03:00 | 6m15s | 0k | 27k | 187k | 2.62M | **2.83M** |
| ✅ K07 test-writer | 🔵 sonnet | 08:56:44 | 09:02:14 | 5m30s | 0k | 31k | 188k | 1.92M | **2.14M** |
| ✅ K08 test-writer | 🔵 sonnet | 08:56:45 | 09:05:50 | 9m05s | 0k | 39k | 230k | 2.82M | **3.09M** |
| ✅ K09 test-writer | 🔵 sonnet | 08:58:45 | 09:05:13 | 6m27s | 0k | 31k | 189k | 2.15M | **2.37M** |
| ✅ K10 test-writer | 🔵 sonnet | 08:58:57 | 09:02:51 | 3m53s | 0k | 20k | 164k | 1.74M | **1.92M** |
| ✅ K11 test-writer | 🔵 sonnet | 09:00:23 | 09:07:01 | 6m38s | 0k | 35k | 197k | 2.10M | **2.33M** |
| ✅ K12 test-writer | 🔵 sonnet | 09:00:51 | 09:05:44 | 4m53s | 0k | 17k | 162k | 1.59M | **1.77M** |
| ✅ integrate Waves | 🟢 haiku | 09:07:05 | 09:07:18 | 0m13s | 0k | 0k | 35k | 31k | **67k** |
| ✅ K13 implementer | 🔵 sonnet | 09:07:19 | 09:09:25 | 2m05s | 0k | 5k | 48k | 222k | **276k** |
| ✅ K14 implementer | 🔵 sonnet | 09:07:20 | 09:09:33 | 2m13s | 0k | 5k | 49k | 180k | **234k** |
| ✅ integrate Waves | 🟢 haiku | 09:09:36 | 09:09:44 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K15 implementer | 🔵 sonnet | 09:09:45 | 09:11:58 | 2m12s | 0k | 5k | 56k | 242k | **304k** |
| ✅ integrate Waves | 🟢 haiku | 09:12:01 | 09:12:07 | 0m06s | 0k | 0k | 32k | 34k | **66k** |
| ❌ K16 doc-writer | 🟢 haiku | 09:12:08 | 09:14:19 | 2m11s | 0k | 21k | 107k | 1.35M | **1.48M** |
| ✅ blocker claims Wave 4 | 🟢 haiku | 09:14:23 | 09:14:28 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K16 doc-writer | 🟢 haiku | 09:14:29 | 09:17:23 | 2m53s | 0k | 31k | 116k | 2.13M | **2.27M** |
| ✅ events T5.27 | 🟢 haiku | 09:17:26 | 09:17:33 | 0m06s | 0k | 1k | 33k | 34k | **70k** |

### 3. ticket-run · 2026-12-28 09:19:09 to 10:24:30 · ⏱️ 1h05m21s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 09:19:09 | 09:19:44 | 0m35s | 2 |
| Waves | 09:19:45 | 09:22:52 | 3m07s | 4 |
| Verify | 09:22:53 | 10:00:44 | 37m51s | 7 |
| Review | 10:00:44 | 10:24:01 | 23m16s | 6 |
| Finish | 10:24:02 | 10:24:30 | 0m28s | 2 |

Tokens of this run: 0k · 99k · 1.14M · 5.13M · **6.37M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.27 | 🟢 haiku | 09:19:09 | 09:19:35 | 0m26s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/1 T5.27 | 🟢 haiku | 09:19:35 | 09:19:44 | 0m09s | 0k | 2k | 33k | 34k | **70k** |
| ✅ K16 doc-writer | 🟢 haiku | 09:19:45 | 09:21:47 | 2m02s | 0k | 20k | 99k | 1.30M | **1.42M** |
| ✅ integrate Waves | 🟢 haiku | 09:21:52 | 09:21:58 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K17 doc-writer | 🟢 haiku | 09:22:00 | 09:22:46 | 0m46s | 0k | 8k | 64k | 405k | **479k** |
| ✅ integrate Waves | 🟢 haiku | 09:22:46 | 09:22:52 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 09:22:53 | 09:40:40 | 17m47s | 0k | 1k | 71k | 0k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 09:40:41 | 09:40:55 | 0m14s | 0k | 4k | 38k | 31k | **74k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 09:40:55 | 09:42:48 | 1m52s | 0k | 3k | 55k | 234k | **293k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 09:40:56 | 09:42:48 | 1m52s | 0k | 2k | 50k | 176k | **229k** |
| ✅ integrate Verify | 🟢 haiku | 09:42:53 | 09:43:00 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 09:43:00 | 10:00:33 | 17m33s | 0k | 0k | 65k | 4k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 10:00:35 | 10:00:44 | 0m09s | 0k | 2k | 37k | 31k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 10:00:44 | 10:03:53 | 3m08s | 0k | 14k | 124k | 1.45M | **1.59M** |
| ✅ FIX-K16+K17 doc-writer (fix) | 🟢 haiku | 10:03:53 | 10:05:47 | 1m54s | 0k | 18k | 100k | 1.04M | **1.16M** |
| ✅ integrate Review | 🟢 haiku | 10:05:49 | 10:05:56 | 0m06s | 0k | 0k | 35k | 31k | **67k** |
| ✅ READMEs of review fix 1 | 🟢 haiku | 10:05:56 | 10:06:04 | 0m08s | 0k | 2k | 33k | 34k | **70k** |
| ✅ verifier after review 1 | 🟢 haiku | 10:06:05 | 10:23:50 | 17m45s | 0k | 0k | 70k | 0k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 10:23:51 | 10:24:01 | 0m10s | 0k | 3k | 37k | 31k | **72k** |
| ✅ events T5.27 | 🟢 haiku | 10:24:02 | 10:24:09 | 0m07s | 0k | 1k | 34k | 35k | **70k** |
| ✅ scribe T5.27 | 🟢 haiku | 10:24:09 | 10:24:30 | 0m21s | 0k | 5k | 54k | 141k | **201k** |

### 4. ticket-run · 2026-12-28 10:26:29 to 10:47:58 · ⏱️ 21m29s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 10:26:29 | 10:27:09 | 0m40s | 2 |
| Waves | | | not run | 0 |
| Verify | 10:27:10 | 10:44:46 | 17m36s | 2 |
| Review | 10:44:47 | 10:46:11 | 1m24s | 1 |
| Finish | 10:46:11 | 10:47:58 | 1m47s | 5 |

Tokens of this run: 0k · 39k · 533k · 1.87M · **2.44M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.27 | 🟢 haiku | 10:26:29 | 10:27:00 | 0m31s | 0k | 4k | 36k | 35k | **76k** |
| ✅ outline 1/1 T5.27 | 🟢 haiku | 10:27:00 | 10:27:09 | 0m09s | 0k | 2k | 33k | 33k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 10:27:10 | 10:44:36 | 17m26s | 0k | 0k | 64k | 4k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 10:44:37 | 10:44:46 | 0m09s | 0k | 2k | 36k | 30k | **69k** |
| ✅ reviewer round 1 | 🟣 opus | 10:44:47 | 10:46:11 | 1m24s | 0k | 7k | 86k | 887k | **981k** |
| ✅ events T5.27 | 🟢 haiku | 10:46:11 | 10:46:15 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ scribe T5.27 | 🟢 haiku | 10:46:16 | 10:46:40 | 0m23s | 0k | 5k | 46k | 118k | **170k** |
| ✅ explainer T5.27 | 🔵 sonnet | 10:46:16 | 10:47:50 | 1m33s | 0k | 14k | 135k | 655k | **805k** |
| ✅ docs check T5.27 1 | 🟢 haiku | 10:47:50 | 10:47:53 | 0m03s | 0k | 0k | 31k | 33k | **65k** |
| ✅ timings T5.27 | 🟢 haiku | 10:47:54 | 10:47:58 | 0m03s | 0k | 0k | 31k | 33k | **66k** |

### 5. ticket-run · 2026-12-28 11:08:54 to 11:10:12 · ⏱️ 1m18s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 11:08:54 | 11:09:37 | 0m43s | 2 |
| Waves | | | not run | 0 |
| Verify | 11:09:37 | 11:09:51 | 0m13s | 2 |
| Review | | | not run | 0 |
| Finish | 11:09:51 | 11:10:12 | 0m20s | 3 |

Tokens of this run: 0k · 9k · 251k · 249k · **510k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T5.27 | 🟢 haiku | 11:08:54 | 11:09:27 | 0m33s | 0k | 3k | 37k | 36k | **77k** |
| ✅ outline 1/1 T5.27 | 🟢 haiku | 11:09:28 | 11:09:37 | 0m08s | 0k | 2k | 34k | 35k | **72k** |
| ✅ verifier round 1 | 🟢 haiku | 11:09:37 | 11:09:44 | 0m07s | 0k | 0k | 38k | 34k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 11:09:45 | 11:09:51 | 0m05s | 0k | 1k | 33k | 35k | **70k** |
| ✅ events T5.27 | 🟢 haiku | 11:09:51 | 11:10:03 | 0m11s | 0k | 0k | 33k | 35k | **69k** |
| ✅ docs check T5.27 1 | 🟢 haiku | 11:10:04 | 11:10:07 | 0m03s | 0k | 0k | 33k | 35k | **69k** |
| 🔄 integrator finish T5.27 | 🔵 sonnet | 11:10:08 | 11:10:12 | 0m03s | 0k | 0k | 41k | 36k | **77k** |
<!-- /timings -->
