# 🎫 T9.05: Install scripts, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-05 Install scripts](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md)
- [📌 REQ-T09-06 Errors that say what to do](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [📌 REQ-T09-02 Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
- [📌 REQ-T09-03 Plain output without a TTY or with `NO_COLOR`](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)
- [🏗️ Repository layout](../../technical/layout.md)
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-22 15:33 | Plan written: 9 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-22 15:38 | Plan fixed: 9 tasks, 3 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-22 15:52 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-22 17:22 | Wave 1: K01 integrated before the retry of K03, K04, which needs their files | workflow | 🔁 |
| 2026-12-22 17:22 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-22 17:22 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-22 17:22 | Wave 1: 5 of 5 tasks done | workers | ✅ |
| 2026-12-22 17:22 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-22 17:22 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-22 17:22 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-22 17:22 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-22 17:22 | Verify 2 | verifier | ❌ 1 failures |
| 2026-12-22 17:22 | Verify 3 | verifier | ❌ 1 failures |
| 2026-12-22 17:22 | Stopped: checks failing. Open: plan view docs/tickets/T9.05/PLAN.md: docs/tickets/T9.05/PLAN.md: the readable view is out of date. Run plan.py render --ticket T9.05. | workflow | ❌ |
| 2026-12-22 17:22 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T9.05 continues it | workflow | ⚠️ |
| 2026-12-22 18:07 | Verify 1 | verifier | ✅ passed |
| 2026-12-22 18:07 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 5 follow-ups |
| 2026-12-22 18:07 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-22 18:07 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 2 follow-ups |
| 2026-12-22 18:07 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-22 18:58 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-22 18:58 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-22 18:58 | Verify 2 | verifier | ❌ 1 failures |
| 2026-12-22 18:58 | Verify 3 | verifier | ❌ 1 failures |
| 2026-12-22 18:58 | Stopped: checks failing. Open: plan view docs/tickets/T9.05/PLAN.md: docs/tickets/T9.05/PLAN.md: the readable view is out of date. Run plan.py render --ticket T9.05. | workflow | ❌ |
| 2026-12-22 18:58 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T9.05 continues it | workflow | ⚠️ |
| 2026-12-22 19:16 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-22 19:16 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| packaging/install/install.sh packaging/install/install.ps1 tests/e2e/packaging/install/shell/test_install.py tests/e2e/packaging/install/powershell/test_install.py | The 'already installed' check is a substring match: grep -qF "$version" in install.sh and .Contains($version) in install.ps1. Asking for 1.2.3 while 11.2.3 or 1.2.30 is installed prints 'already installed' and installs nothing, so a downgrade to such a version is silently skipped. Compare the exact version token of the --version output, for example the last field equal to the version, and add a test with an installed stub that reports a different version holding the target as a substring. |
| packaging/install/README.md | Two fixes. First, the Testing section links to tests/e2e/packaging/install/README.md, which does not exist: point it to tests/e2e/README.md#the-install-scripts. Second, 'A failure removes the temporary files and leaves the earlier install as it was' is not true when the --version check after the swap fails. install.sh has already run rm -rf on the old program, and the finally block of install.ps1 deletes the copy it kept aside. Change the claim or the code. Also, 'The Path line is printed ... only once' does not hold for install.ps1, which prints the $env:Path line again on an 'already installed' run. |
| tests/e2e/README.md | The 'Criterion' table numbers 1 to 10 do not match the acceptance criteria of docs/tickets/T9.05/TICKET.md. For example, criterion 2 there is the install folder setting, while TICKET.md criterion 2 is Windows, and criterion 3 is the requested version, while TICKET.md criterion 3 is the checksum refusal. Renumber the rows to follow TICKET.md, or drop the claim that they are its criteria. |
| packaging/README.md .github/workflows/README.md | packaging/README.md still lists the install scripts as 'Proposed for P9 and later, not built here'. In .github/workflows/README.md, the package-binaries.yml triggers and steps leave out tests/e2e/packaging/** and the new 'Install scripts' step. Update both once their holders release them, in the next ticket that holds them or in a short follow-up ticket. |
| tests/e2e/packaging/install/shell/test_install.py | test_a_second_run_does_nothing does not assert that the first run_shell exited 0, so a failing first run could make the snapshot comparison pass for the wrong reason. Assert the first run's return code, as the PowerShell twin does. |
| packaging/install/install.ps1 tests/e2e/packaging/install/powershell/test_install.py | The drive-root refusal (install.ps1 lines 63-71: 'C:', 'C:\', and a root after GetFullPath, including a UNC share root) has no test. Add a parametrised Windows test in TestPowershellInstall that sets HSCAFFOLD_INSTALL_DIR to 'C:' and 'C:\' and asserts exit code 2, the cause and action lines, and that nothing was written. |
| packaging/install/install.ps1 | In the rollback catch (lines 140-144), a failing Remove-Item or Move-Item replaces the original error, and the finally block then deletes $staging with the previous install still in $staging\previous. Wrap each rollback step so it continues, and leave $staging in place (and name it in the message) when a moved entry could not be restored. Also rename the loop variable `$name` on line 141, which shadows the archive name. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.05` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-22 15:22:00 |
| 🕒 Last activity | 2026-12-22 19:16:56 |
| ⏱️ **Overall ticket time** (first start to last activity) | **3h54m55s** |
| 🤖 Time with agents working (sum of runs) | 3h29m29s |
| ⏸️ Time between runs (approvals, fixes) | 25m26s |
| 🔁 Workflow runs | 5 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **14.51M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 32k · 75k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 82k | 2.30M | 2.87M | **5.25M** |
| 🔵 sonnet | 0k | 94k | 862k | 3.75M | **4.70M** |
| 🟣 opus | 0k | 146k | 426k | 3.98M | **4.55M** |
| **All models** | 0k | 322k | 3.59M | 10.59M | **14.51M** |

### 1. ticket-plan · 2026-12-22 15:22:00 to 15:38:56 · ⏱️ 16m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 15:22:00 | 15:23:06 | 1m05s | 3 |
| Check | 15:23:06 | 15:23:13 | 0m07s | 1 |
| Plan | 15:23:13 | 15:33:39 | 10m25s | 1 |
| Write | 15:33:39 | 15:38:56 | 5m16s | 5 |

Tokens of this run: 0k · 136k · 485k · 2.89M · **3.52M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.05 | 🟢 haiku | 15:22:00 | 15:22:13 | 0m13s | 0k | 0k | 32k | 34k | **67k** |
| ✅ claim T9.05 | 🟢 haiku | 15:22:13 | 15:22:24 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ ticket-writer T9.05 | 🔵 sonnet | 15:22:24 | 15:23:06 | 0m42s | 0k | 7k | 56k | 349k | **413k** |
| ✅ check TICKET.md T9.05 | 🟢 haiku | 15:23:06 | 15:23:13 | 0m07s | 0k | 0k | 32k | 35k | **68k** |
| ✅ planner T9.05 | 🟣 opus | 15:23:13 | 15:33:39 | 10m25s | 0k | 80k | 140k | 2.11M | **2.33M** |
| ✅ plan.py write T9.05 | 🟢 haiku | 15:33:39 | 15:33:43 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| ✅ check PLAN.md T9.05 | 🟢 haiku | 15:33:43 | 15:33:51 | 0m07s | 0k | 1k | 34k | 35k | **71k** |
| ✅ planner fix T9.05 | 🟣 opus | 15:33:51 | 15:38:36 | 4m44s | 0k | 44k | 86k | 160k | **291k** |
| ✅ plan.py write fix T9.05 | 🟢 haiku | 15:38:36 | 15:38:40 | 0m04s | 0k | 0k | 3k | 64k | **68k** |
| ✅ check PLAN.md fix T9.05 | 🟢 haiku | 15:38:40 | 15:38:56 | 0m15s | 0k | 1k | 34k | 35k | **71k** |

### 2. ticket-run · 2026-12-22 15:53:04 to 17:22:24 · ⏱️ 1h29m20s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:53:04 | 15:55:31 | 2m27s | 4 |
| Waves | 15:55:32 | 16:21:57 | 26m24s | 15 |
| Verify | 16:21:57 | 17:22:16 | 1h00m18s | 8 |
| Review | | | not run | 0 |
| Finish | 17:22:16 | 17:22:24 | 0m08s | 1 |

Tokens of this run: 0k · 105k · 1.38M · 3.89M · **5.38M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.05 | 🟢 haiku | 15:53:04 | 15:53:50 | 0m46s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T9.05 | 🟢 haiku | 15:53:50 | 15:53:55 | 0m04s | 0k | 0k | 33k | 35k | **69k** |
| ✅ outline 2/3 T9.05 | 🟢 haiku | 15:53:50 | 15:54:09 | 0m18s | 0k | 0k | 33k | 35k | **69k** |
| ✅ outline 3/3 T9.05 | 🟢 haiku | 15:53:50 | 15:55:31 | 1m41s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K01 test-writer | 🔵 sonnet | 15:55:32 | 16:15:50 | 20m17s | 0k | 9k | 54k | 404k | **469k** |
| ✅ K02 test-writer | 🔵 sonnet | 15:55:33 | 16:15:45 | 20m12s | 0k | 5k | 90k | 336k | **432k** |
| ❌ K03 test-writer | 🔵 sonnet | 15:55:34 | 16:16:00 | 20m25s | 0k | 11k | 104k | 300k | **416k** |
| ❌ K04 test-writer | 🔵 sonnet | 15:55:35 | 16:10:54 | 15m19s | 0k | 9k | 99k | 343k | **451k** |
| ✅ K05 test-writer | 🔵 sonnet | 15:55:36 | 16:10:54 | 15m18s | 0k | 1k | 38k | 123k | **163k** |
| ✅ integrate Waves | 🟢 haiku | 16:16:00 | 16:16:07 | 0m07s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K03 test-writer | 🔵 sonnet | 16:16:08 | 16:18:47 | 2m39s | 0k | 10k | 54k | 298k | **363k** |
| ✅ K04 test-writer | 🔵 sonnet | 16:16:09 | 16:19:11 | 3m02s | 0k | 7k | 50k | 285k | **343k** |
| ✅ integrate Waves | 🟢 haiku | 16:19:11 | 16:19:21 | 0m09s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K06 implementer | 🔵 sonnet | 16:19:22 | 16:20:30 | 1m08s | 0k | 6k | 51k | 239k | **298k** |
| ✅ K07 implementer | 🔵 sonnet | 16:19:22 | 16:20:39 | 1m16s | 0k | 9k | 52k | 289k | **351k** |
| ✅ K08 implementer | 🔵 sonnet | 16:19:23 | 16:19:37 | 0m14s | 0k | 0k | 34k | 79k | **115k** |
| ✅ integrate Waves | 🟢 haiku | 16:20:39 | 16:20:47 | 0m08s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K09 doc-writer | 🟢 haiku | 16:20:48 | 16:21:50 | 1m02s | 0k | 12k | 77k | 567k | **657k** |
| ✅ integrate Waves | 🟢 haiku | 16:21:50 | 16:21:57 | 0m06s | 0k | 0k | 32k | 34k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 16:21:57 | 16:37:38 | 15m40s | 0k | 0k | 61k | 9k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 16:37:38 | 16:37:46 | 0m08s | 0k | 2k | 33k | 34k | **70k** |
| ✅ DOC-PLAN.md scribe (fix) | 🟢 haiku | 16:37:46 | 16:37:55 | 0m08s | 0k | 0k | 38k | 110k | **149k** |
| ✅ verifier round 2 | 🟢 haiku | 16:37:55 | 17:07:03 | 29m08s | 0k | 0k | 69k | 4k | **75k** |
| ✅ verdict page 0 | 🟢 haiku | 17:07:03 | 17:07:12 | 0m08s | 0k | 2k | 36k | 31k | **70k** |
| ✅ DOC-PLAN.md scribe (fix) | 🟢 haiku | 17:07:12 | 17:07:19 | 0m07s | 0k | 0k | 38k | 71k | **110k** |
| ✅ verifier round 3 | 🟢 haiku | 17:07:19 | 17:22:07 | 14m48s | 0k | 0k | 61k | 9k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 17:22:07 | 17:22:16 | 0m08s | 0k | 2k | 33k | 34k | **71k** |
| ✅ events T9.05 | 🟢 haiku | 17:22:16 | 17:22:24 | 0m08s | 0k | 1k | 34k | 35k | **72k** |

### 3. ticket-run · 2026-12-22 17:25:18 to 18:08:14 · ⏱️ 42m56s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 17:25:18 | 17:25:49 | 0m31s | 4 |
| Waves | | | not run | 0 |
| Verify | 17:25:49 | 17:41:47 | 15m58s | 2 |
| Review | 17:41:47 | 18:07:04 | 25m16s | 6 |
| Finish | 18:07:04 | 18:08:14 | 1m10s | 5 |

Tokens of this run: 0k · 53k · 829k · 2.92M · **3.80M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.05 | 🟢 haiku | 17:25:18 | 17:25:44 | 0m26s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/3 T9.05 | 🟢 haiku | 17:25:44 | 17:25:48 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 2/3 T9.05 | 🟢 haiku | 17:25:44 | 17:25:49 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 3/3 T9.05 | 🟢 haiku | 17:25:44 | 17:25:48 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 17:25:49 | 17:41:39 | 15m50s | 0k | 0k | 66k | 4k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 17:41:39 | 17:41:47 | 0m07s | 0k | 1k | 33k | 34k | **69k** |
| ✅ reviewer round 1 | 🟣 opus | 17:41:47 | 17:44:38 | 2m51s | 0k | 18k | 145k | 1.58M | **1.74M** |
| ✅ FIX-K07+K04+K09 implementer (fix) | 🔵 sonnet | 17:44:39 | 17:52:09 | 7m29s | 0k | 5k | 46k | 309k | **361k** |
| ✅ integrate Review | 🟢 haiku | 17:52:09 | 17:52:16 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 17:52:16 | 18:06:25 | 14m09s | 0k | 0k | 69k | 38k | **108k** |
| ✅ verdict page 0 | 🟢 haiku | 18:06:25 | 18:06:34 | 0m08s | 0k | 1k | 36k | 31k | **69k** |
| ✅ reviewer round 2 | 🟣 opus | 18:06:34 | 18:07:04 | 0m29s | 0k | 3k | 53k | 133k | **190k** |
| ✅ events T9.05 | 🟢 haiku | 18:07:04 | 18:07:09 | 0m05s | 0k | 0k | 32k | 34k | **68k** |
| ✅ scribe T9.05 | 🟢 haiku | 18:07:09 | 18:07:33 | 0m23s | 0k | 5k | 47k | 168k | **221k** |
| ✅ explainer T9.05 | 🔵 sonnet | 18:07:09 | 18:08:05 | 0m56s | 0k | 8k | 67k | 339k | **415k** |
| ✅ docs check T9.05 1 | 🟢 haiku | 18:08:05 | 18:08:10 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T9.05 | 🟢 haiku | 18:08:10 | 18:08:14 | 0m04s | 0k | 0k | 32k | 34k | **67k** |

### 4. ticket-run · 2026-12-22 18:13:19 to 18:58:48 · ⏱️ 45m29s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 18:13:19 | 18:13:49 | 0m30s | 4 |
| Waves | | | not run | 0 |
| Verify | 18:13:49 | 18:58:39 | 44m50s | 8 |
| Review | | | not run | 0 |
| Finish | 18:58:39 | 18:58:48 | 0m09s | 1 |

Tokens of this run: 0k · 16k · 531k · 493k · **1.04M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.05 | 🟢 haiku | 18:13:19 | 18:13:44 | 0m25s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T9.05 | 🟢 haiku | 18:13:44 | 18:13:49 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| ✅ outline 2/3 T9.05 | 🟢 haiku | 18:13:44 | 18:13:49 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| ✅ outline 3/3 T9.05 | 🟢 haiku | 18:13:44 | 18:13:49 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 18:13:49 | 18:30:03 | 16m14s | 0k | 0k | 62k | 9k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 18:30:03 | 18:30:11 | 0m08s | 0k | 2k | 33k | 34k | **70k** |
| ✅ DOC-PLAN.md scribe (fix) | 🟢 haiku | 18:30:11 | 18:30:19 | 0m08s | 0k | 0k | 38k | 71k | **111k** |
| ✅ verifier round 2 | 🟢 haiku | 18:30:19 | 18:45:06 | 14m46s | 0k | 0k | 65k | 43k | **109k** |
| ✅ verdict page 0 | 🟢 haiku | 18:45:06 | 18:45:15 | 0m08s | 0k | 2k | 33k | 34k | **70k** |
| ✅ DOC-PLAN.md scribe (fix) | 🟢 haiku | 18:45:15 | 18:45:21 | 0m06s | 0k | 0k | 32k | 76k | **110k** |
| ✅ verifier round 3 | 🟢 haiku | 18:45:21 | 18:58:30 | 13m08s | 0k | 0k | 61k | 9k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 18:58:30 | 18:58:39 | 0m09s | 0k | 2k | 34k | 35k | **71k** |
| ✅ events T9.05 | 🟢 haiku | 18:58:39 | 18:58:48 | 0m09s | 0k | 1k | 33k | 35k | **70k** |

### 5. ticket-run · 2026-12-22 19:02:08 to 19:16:56 · ⏱️ 14m47s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 19:02:08 | 19:02:40 | 0m31s | 4 |
| Waves | | | not run | 0 |
| Verify | 19:02:40 | 19:16:32 | 13m51s | 2 |
| Review | | | not run | 0 |
| Finish | 19:16:32 | 19:16:56 | 0m23s | 5 |

Tokens of this run: 0k · 10k · 359k · 395k · **765k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.05 | 🟢 haiku | 19:02:08 | 19:02:35 | 0m26s | 0k | 3k | 35k | 35k | **75k** |
| ✅ outline 1/3 T9.05 | 🟢 haiku | 19:02:35 | 19:02:40 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 2/3 T9.05 | 🟢 haiku | 19:02:35 | 19:02:40 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 3/3 T9.05 | 🟢 haiku | 19:02:35 | 19:02:40 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 19:02:40 | 19:16:24 | 13m43s | 0k | 0k | 64k | 43k | **107k** |
| ✅ verdict page 0 | 🟢 haiku | 19:16:24 | 19:16:32 | 0m07s | 0k | 1k | 33k | 34k | **69k** |
| ✅ events T9.05 | 🟢 haiku | 19:16:32 | 19:16:41 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T9.05 1 | 🟢 haiku | 19:16:41 | 19:16:45 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ explainer T9.05 (fix links) | 🔵 sonnet | 19:16:45 | 19:16:50 | 0m05s | 0k | 0k | 32k | 39k | **72k** |
| ✅ docs check T9.05 2 | 🟢 haiku | 19:16:50 | 19:16:54 | 0m03s | 0k | 0k | 3k | 63k | **67k** |
| 🔄 integrator finish T9.05 | 🔵 sonnet | 19:16:54 | 19:16:56 | 0m02s | 0k | 0k | 28k | 6k | **35k** |
<!-- /timings -->
