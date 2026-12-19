# T9.01: Binaries for every platform, progress

**Status:** 🟡 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md#tests)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📜 D8 Apache-2.0 licence](../../specs/06-decisions/vision/d8-apache-2-licence.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📦 T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure)
- [📜 Licences of dependencies](../../specs/05-non-functional/licences-of-dependencies.md#measure)
<!-- /ticket:specs -->

## 📝 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-19 18:25 | Plan written: 10 tasks, 3 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-19 18:40 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-19 19:28 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-19 19:28 | Wave 1: 4 of 4 tasks done | workers | ✅ |
| 2026-12-19 19:28 | Wave 2: 1 blocking file(s) sent to their owners: tests/packaging/freeze/binary/test_init.py | workers | 🔁 |
| 2026-12-19 19:28 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 19:28 | Wave 2: 4 of 4 tasks done | workers | ✅ |
| 2026-12-19 19:28 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-19 19:28 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-19 19:28 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-19 19:28 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 19:28 | Verify 2 | verifier | ❌ 1 failures |
| 2026-12-19 19:28 | Stopped: checks failing. Open: pytest tests: Git host: plain, main: main, development: develop | workflow | ❌ |
| 2026-12-19 19:28 | 1 failure(s) name no file, so no task could take them: pytest tests: Git host: plain, main: main, development: develop | workflow | ⛔ |
| 2026-12-19 19:28 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T9.01 continues it | workflow | ⚠️ |
| 2026-12-19 19:45 | Verify 1 | verifier | ✅ passed |
| 2026-12-19 19:45 | Review 1 (full) | reviewer | ✅ 0 blocking, 7 follow-ups |
| 2026-12-19 19:45 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-19 20:02 | The person reviewed the code and approved the push | 👤 person | 🟢 |
| 2026-12-19 20:29 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-19 20:29 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.01` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-19 17:58:11 |
| 🕒 Last activity | 2026-12-19 20:29:37 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h31m26s** |
| 🤖 Time with agents working (sum of runs) | 2h00m46s |
| ⏸️ Time between runs (approvals, fixes) | 30m39s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **9.53M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 32k · 37k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 61k | 1.49M | 1.99M | **3.54M** |
| 🔵 sonnet | 0k | 64k | 681k | 3.19M | **3.93M** |
| 🟣 opus | 0k | 70k | 209k | 1.77M | **2.05M** |
| **All models** | 0k | 196k | 2.38M | 6.95M | **9.53M** |

### 1. ticket-plan · 2026-12-19 17:58:11 to 18:26:07 · ⏱️ 27m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 17:58:11 | 18:03:55 | 5m44s | 3 |
| Check | 18:03:58 | 18:05:20 | 1m22s | 3 |
| Plan | 18:05:22 | 18:12:14 | 6m52s | 1 |
| Write | 18:12:14 | 18:26:07 | 13m52s | 3 |

Tokens of this run: 0k · 62k · 367k · 1.90M · **2.33M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.01 | 🟢 haiku | 17:58:11 | 17:58:20 | 0m09s | 0k | 0k | 31k | 34k | **66k** |
| ✅ claim T9.01 | 🟢 haiku | 17:58:23 | 18:01:22 | 2m59s | 0k | 0k | 32k | 34k | **66k** |
| ✅ ticket-writer T9.01 | 🔵 sonnet | 18:01:24 | 18:03:55 | 2m31s | 0k | 7k | 67k | 569k | **644k** |
| ✅ check TICKET.md T9.01 | 🟢 haiku | 18:03:58 | 18:04:30 | 0m32s | 0k | 0k | 32k | 34k | **67k** |
| ✅ ticket-writer fix T9.01 | 🔵 sonnet | 18:04:31 | 18:04:39 | 0m08s | 0k | 1k | 33k | 115k | **149k** |
| ✅ check TICKET.md T9.01 | 🟢 haiku | 18:04:40 | 18:05:20 | 0m40s | 0k | 0k | 3k | 63k | **67k** |
| ✅ planner T9.01 | 🟣 opus | 18:05:22 | 18:12:14 | 6m52s | 0k | 50k | 99k | 982k | **1.13M** |
| ✅ plan.py write T9.01 | 🟢 haiku | 18:12:14 | 18:22:14 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ plan.py write T9.01 | 🟢 haiku | 18:22:14 | 18:25:51 | 3m36s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T9.01 | 🟢 haiku | 18:25:52 | 18:26:07 | 0m14s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2026-12-19 18:40:52 to 19:29:03 · ⏱️ 48m10s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 18:40:52 | 18:42:04 | 1m11s | 4 |
| Waves | 18:42:05 | 18:57:25 | 15m19s | 16 |
| Verify | 18:57:26 | 19:28:46 | 31m19s | 6 |
| Review | | | not run | 0 |
| Finish | 19:28:46 | 19:29:03 | 0m16s | 1 |

Tokens of this run: 0k · 80k · 1.12M · 3.31M · **4.51M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.01 | 🟢 haiku | 18:40:52 | 18:41:37 | 0m44s | 0k | 3k | 36k | 36k | **75k** |
| ✅ outline 1/3 T9.01 | 🟢 haiku | 18:41:37 | 18:42:04 | 0m26s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T9.01 | 🟢 haiku | 18:41:37 | 18:41:55 | 0m18s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 3/3 T9.01 | 🟢 haiku | 18:41:37 | 18:42:04 | 0m26s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K01 test-writer | 🔵 sonnet | 18:42:05 | 18:48:58 | 6m53s | 0k | 7k | 49k | 325k | **382k** |
| ✅ K02 test-writer | 🔵 sonnet | 18:42:05 | 18:45:18 | 3m13s | 0k | 7k | 51k | 270k | **329k** |
| ✅ K03 test-writer | 🔵 sonnet | 18:42:05 | 18:46:37 | 4m31s | 0k | 6k | 45k | 272k | **324k** |
| ✅ K04 test-writer | 🔵 sonnet | 18:42:06 | 18:49:32 | 7m26s | 0k | 4k | 41k | 170k | **215k** |
| ✅ integrate Waves | 🟢 haiku | 18:49:35 | 18:50:51 | 1m15s | 0k | 0k | 32k | 35k | **68k** |
| ✅ K05 implementer | 🔵 sonnet | 18:50:54 | 18:52:07 | 1m12s | 0k | 7k | 49k | 292k | **350k** |
| ✅ K06 implementer | 🔵 sonnet | 18:50:54 | 18:51:34 | 0m40s | 0k | 4k | 42k | 174k | **221k** |
| ❌ K07 implementer | 🔵 sonnet | 18:50:55 | 18:53:10 | 2m15s | 0k | 2k | 41k | 215k | **259k** |
| ✅ K08 implementer | 🔵 sonnet | 18:50:55 | 18:53:01 | 2m06s | 0k | 1k | 35k | 81k | **118k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 18:53:11 | 18:54:34 | 1m23s | 0k | 0k | 36k | 82k | **119k** |
| ✅ integrate Waves | 🟢 haiku | 18:54:34 | 18:54:55 | 0m20s | 0k | 0k | 32k | 35k | **68k** |
| ✅ K07 implementer | 🔵 sonnet | 18:54:56 | 18:55:50 | 0m53s | 0k | 1k | 38k | 169k | **209k** |
| ✅ integrate Waves | 🟢 haiku | 18:55:51 | 18:56:10 | 0m18s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K09 doc-writer | 🟢 haiku | 18:56:11 | 18:57:11 | 0m59s | 0k | 9k | 58k | 359k | **427k** |
| ✅ K10 doc-writer | 🟢 haiku | 18:56:12 | 18:57:03 | 0m51s | 0k | 7k | 53k | 293k | **354k** |
| ✅ integrate Waves | 🟢 haiku | 18:57:13 | 18:57:25 | 0m11s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 18:57:26 | 19:10:06 | 12m39s | 0k | 1k | 67k | 4k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 19:10:06 | 19:10:22 | 0m16s | 0k | 2k | 35k | 35k | **73k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 19:10:23 | 19:13:42 | 3m18s | 0k | 1k | 38k | 169k | **209k** |
| ✅ integrate Verify | 🟢 haiku | 19:13:47 | 19:14:54 | 1m07s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 2 | 🟢 haiku | 19:14:55 | 19:28:31 | 13m35s | 0k | 0k | 67k | 4k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 19:28:32 | 19:28:46 | 0m13s | 0k | 2k | 34k | 35k | **72k** |
| ✅ events T9.01 | 🟢 haiku | 19:28:46 | 19:29:03 | 0m16s | 0k | 1k | 35k | 36k | **73k** |

### 3. ticket-run · 2026-12-19 19:29:24 to 19:47:28 · ⏱️ 18m03s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 19:29:24 | 19:30:13 | 0m48s | 4 |
| Waves | | | not run | 0 |
| Verify | 19:30:14 | 19:42:49 | 12m35s | 2 |
| Review | 19:42:50 | 19:45:51 | 3m01s | 1 |
| Finish | 19:45:51 | 19:47:28 | 1m36s | 5 |

Tokens of this run: 0k · 44k · 554k · 1.48M · **2.08M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.01 | 🟢 haiku | 19:29:24 | 19:30:01 | 0m36s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/3 T9.01 | 🟢 haiku | 19:30:01 | 19:30:13 | 0m11s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 2/3 T9.01 | 🟢 haiku | 19:30:01 | 19:30:07 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 3/3 T9.01 | 🟢 haiku | 19:30:01 | 19:30:08 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 19:30:14 | 19:42:33 | 12m19s | 0k | 0k | 60k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 19:42:35 | 19:42:49 | 0m14s | 0k | 1k | 33k | 34k | **69k** |
| ✅ reviewer round 1 | 🟣 opus | 19:42:50 | 19:45:51 | 3m01s | 0k | 19k | 110k | 792k | **922k** |
| ✅ events T9.01 | 🟢 haiku | 19:45:51 | 19:45:57 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ scribe T9.01 | 🟢 haiku | 19:45:58 | 19:46:23 | 0m25s | 0k | 5k | 48k | 123k | **177k** |
| ✅ explainer T9.01 | 🔵 sonnet | 19:45:58 | 19:47:05 | 1m06s | 0k | 10k | 73k | 279k | **362k** |
| ✅ docs check T9.01 1 | 🟢 haiku | 19:47:05 | 19:47:15 | 0m09s | 0k | 0k | 31k | 34k | **66k** |
| ✅ timings T9.01 | 🟢 haiku | 19:47:16 | 19:47:28 | 0m11s | 0k | 0k | 32k | 34k | **66k** |

### 4. ticket-run · 2026-12-19 20:03:01 to 20:29:37 · ⏱️ 26m36s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 20:03:01 | 20:28:32 | 25m31s | 4 |
| Waves | | | not run | 0 |
| Verify | 20:28:38 | 20:29:18 | 0m40s | 2 |
| Review | | | not run | 0 |
| Finish | 20:29:19 | 20:29:37 | 0m18s | 3 |

Tokens of this run: 0k · 8k · 337k · 251k · **597k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.01 | 🟢 haiku | 20:03:01 | 20:28:14 | 25m13s | 0k | 3k | 66k | 6k | **76k** |
| ✅ outline 1/3 T9.01 | 🟢 haiku | 20:28:15 | 20:28:21 | 0m06s | 0k | 0k | 32k | 35k | **68k** |
| ✅ outline 2/3 T9.01 | 🟢 haiku | 20:28:15 | 20:28:32 | 0m17s | 0k | 0k | 32k | 35k | **68k** |
| ✅ outline 3/3 T9.01 | 🟢 haiku | 20:28:15 | 20:28:28 | 0m12s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 20:28:38 | 20:28:52 | 0m14s | 0k | 0k | 37k | 33k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 20:28:55 | 20:29:18 | 0m23s | 0k | 1k | 33k | 35k | **69k** |
| ✅ events T9.01 | 🟢 haiku | 20:29:19 | 20:29:25 | 0m06s | 0k | 0k | 32k | 35k | **68k** |
| ✅ docs check T9.01 1 | 🟢 haiku | 20:29:28 | 20:29:34 | 0m05s | 0k | 0k | 32k | 35k | **68k** |
| 🔄 integrator finish T9.01 | 🔵 sonnet | 20:29:35 | 20:29:37 | 0m01s | 0k | 0k | 35k | 0k | **35k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| packaging/freeze/bundled_licences.py tests/packaging/freeze/licence/test_bundled_licences.py tests/packaging/freeze/archive/test_content.py | write() (around line 229) copies the licences of the distribution's runtime closure only. The Python runtime and standard library that cx_Freeze bundles (PSF-2.0, whose text must be kept in a derivative distribution) and cx_Freeze's own base are not covered. Copy the runtime's LICENSE (from sys.base_prefix) to licences/python/ and check that cx_Freeze's licence file is in the build. Add a test that fails without it. |
| packaging/freeze/bundled_licences.py | NAME_PATTERN and EXTRA_PATTERN (lines 45-46) are not listed under Attributes: in the class docstring. List them there. |
| packaging/freeze/bundled_licences.py packaging/freeze/build_archive.py tests/packaging/freeze/licence/test_bundled_licences.py tests/packaging/freeze/archive/test_build_archive.py | Both scripts raise the built-in ValueError and FileNotFoundError. bundled_licences.py line ~254 joins several sentences into one string, and build_archive.py line ~130 puts two sentences on one line. Use SE exceptions from an errors file, and put one sentence on each line with # noqa: E501 on the first. The tests then assert the specific exception. |
| packaging/freeze/bundled_licences.py tests/packaging/freeze/licence/test_bundled_licences.py | write() (line ~265) copies each licence file to licences/<name>/<basename>. If two declared License-File entries share a basename in different sub-folders, the second file overwrites the first and is listed twice in the result. Keep the relative path below the dist-info, and add a test. |
| .github/workflows/package-binaries.yml .github/workflows/README.md tests/packaging/freeze/workflow/test_package_binaries.py | Every pull request that touches src/** now runs a 30-minute freeze on Linux, Windows and macOS, as well as the existing freeze job of ci.yml. That overlaps with ci.yml, and macOS minutes cost the most. This choice should be recorded in IMPLEMENTATION.md, or the triggers narrowed (packaging/**, pyproject.toml, uv.lock, push to develop/master, workflow_dispatch). |
| docs/tickets/T9.01/tests-evidences/verdict.json | ruff check and ruff format --check ran only on the new test files, not on packaging/freeze/build_archive.py or packaging/freeze/bundled_licences.py. CI runs ruff on the whole repository, so a format problem would only show on the pull request. The harness's list of touched files for the checks should include packaging/. |
| .github/workflows/README.md packaging/README.md | The new Status line of .github/workflows/README.md (line ~21) is not wrapped at 120 characters like its neighbours. In packaging/README.md, Testing says the tests are grouped into binary/, licence/, archive/, workflow/ and grammar/, but five test files still sit at the root of tests/packaging/freeze/ (test_frozen_binary.py, test_job.py and others). Name them too. |
