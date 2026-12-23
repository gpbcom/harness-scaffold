# 🎫 T9.04: winget and Scoop, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-04 winget and Scoop](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-22 12:30 | Plan written: 8 tasks, 3 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-22 12:58 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-22 13:12 | No task owned tests/packaging/winget/helpers.py: given to K01 | test-writer | ➕ added |
| 2026-12-22 13:17 | Wave 1: tests/packaging/windows/ blocks K03 but names no file of the repository: the failing test tests/packaging/winget/ goes back to its owner (TKT-19) | ticket_tree.py | 📨 |
| 2026-12-22 13:17 | Wave 1: K01 integrated before the retry of K03, which needs their files | workflow | 🔁 |
| 2026-12-22 13:17 | Integrate (Waves): hand-off of K01 refused as a whole, out of its scope: tests/packaging/winget/helpers.py | ticket_tree.py | ⛔ |
| 2026-12-22 13:17 | Integrate (Waves) | runner | ✅ 0 integrated, 1 blocked, not committed |
| 2026-12-22 13:17 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-22 13:17 | Wave 1: tests/packaging/winget/helpers.py blocked K01 and no task owned it: given to K01, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-22 13:17 | Wave 1: 2 of 3 tasks done | workers | ❌ |
| 2026-12-22 13:17 | Stopped in wave 1: K03 not done | workflow | ❌ |
| 2026-12-22 13:26 | Plan change: K03's workflow test moves from tests/packaging/windows/ (refused by the folder-names rule) to tests/packaging/winget/workflow/test_package_winget_scoop.py, and K03's and K06's checks point at that folder | 👤 person | 🟢 |
| 2026-12-22 14:14 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-22 14:14 | Wave 1: 1 of 1 tasks done | workers | ✅ |
| 2026-12-22 14:14 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-22 14:14 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-22 14:14 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-22 14:14 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-22 14:14 | Verify 1 | verifier | ✅ passed |
| 2026-12-22 14:14 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 6 follow-ups |
| 2026-12-22 14:14 | Integrate (Review) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-22 14:14 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 2 follow-ups |
| 2026-12-22 14:14 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-22 15:00 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-22 15:00 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.04` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-22 12:18:13 |
| 🕒 Last activity | 2026-12-22 15:00:15 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h42m01s** |
| 🤖 Time with agents working (sum of runs) | 1h43m34s |
| ⏸️ Time between runs (approvals, fixes) | 58m27s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **10.24M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 39k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 60k | 1.58M | 2.28M | **3.93M** |
| 🔵 sonnet | 0k | 75k | 628k | 2.86M | **3.57M** |
| 🟣 opus | 0k | 78k | 297k | 2.37M | **2.74M** |
| **All models** | 0k | 214k | 2.51M | 7.51M | **10.24M** |

### 1. ticket-plan · 2026-12-22 12:18:13 to 12:30:19 · ⏱️ 12m05s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 12:18:13 | 12:21:42 | 3m28s | 3 |
| Check | 12:21:42 | 12:22:27 | 0m44s | 1 |
| Plan | 12:22:27 | 12:30:00 | 7m32s | 1 |
| Write | 12:30:00 | 12:30:19 | 0m19s | 2 |

Tokens of this run: 0k · 59k · 357k · 1.50M · **1.92M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.04 | 🟢 haiku | 12:18:13 | 12:19:21 | 1m07s | 0k | 0k | 33k | 35k | **68k** |
| ✅ claim T9.04 | 🟢 haiku | 12:19:21 | 12:20:22 | 1m01s | 0k | 0k | 33k | 35k | **69k** |
| ✅ ticket-writer T9.04 | 🔵 sonnet | 12:20:22 | 12:21:42 | 1m20s | 0k | 4k | 57k | 252k | **314k** |
| ✅ check TICKET.md T9.04 | 🟢 haiku | 12:21:42 | 12:22:27 | 0m44s | 0k | 0k | 33k | 35k | **69k** |
| ✅ planner T9.04 | 🟣 opus | 12:22:27 | 12:30:00 | 7m32s | 0k | 51k | 132k | 1.07M | **1.25M** |
| ✅ plan.py write T9.04 | 🟢 haiku | 12:30:00 | 12:30:03 | 0m03s | 0k | 0k | 32k | 35k | **68k** |
| ✅ check PLAN.md T9.04 | 🟢 haiku | 12:30:03 | 12:30:19 | 0m15s | 0k | 1k | 34k | 35k | **72k** |

### 2. ticket-run · 2026-12-22 12:59:20 to 13:17:49 · ⏱️ 18m29s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:59:20 | 13:00:24 | 1m04s | 4 |
| Waves | 13:00:25 | 13:17:49 | 17m24s | 9 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 43k · 577k · 1.63M · **2.25M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.04 | 🟢 haiku | 12:59:20 | 13:00:16 | 0m56s | 0k | 3k | 37k | 37k | **78k** |
| ✅ outline 1/3 T9.04 | 🟢 haiku | 13:00:16 | 13:00:24 | 0m08s | 0k | 0k | 33k | 36k | **70k** |
| ✅ outline 2/3 T9.04 | 🟢 haiku | 13:00:16 | 13:00:24 | 0m08s | 0k | 0k | 33k | 36k | **70k** |
| ✅ outline 3/3 T9.04 | 🟢 haiku | 13:00:16 | 13:00:24 | 0m08s | 0k | 0k | 33k | 36k | **70k** |
| ✅ K01 test-writer | 🔵 sonnet | 13:00:25 | 13:04:07 | 3m42s | 0k | 8k | 48k | 237k | **294k** |
| ✅ K02 test-writer | 🔵 sonnet | 13:00:25 | 13:04:08 | 3m43s | 0k | 6k | 46k | 231k | **284k** |
| ❌ K03 test-writer | 🔵 sonnet | 13:00:26 | 13:06:16 | 5m50s | 0k | 5k | 43k | 225k | **274k** |
| ✅ adopt Wave 1 | 🟢 haiku | 13:06:17 | 13:08:07 | 1m49s | 0k | 0k | 33k | 36k | **70k** |
| ✅ integrate Waves | 🟢 haiku | 13:08:07 | 13:08:15 | 0m07s | 0k | 0k | 34k | 36k | **71k** |
| ❌ K03 test-writer | 🔵 sonnet | 13:08:15 | 13:10:28 | 2m12s | 0k | 6k | 45k | 280k | **332k** |
| ✅ integrate Waves | 🟢 haiku | 13:10:29 | 13:12:07 | 1m38s | 0k | 0k | 33k | 36k | **70k** |
| ✅ adopt Wave 1 | 🟢 haiku | 13:12:07 | 13:12:15 | 0m07s | 0k | 0k | 33k | 35k | **70k** |
| ✅ K01 test-writer | 🔵 sonnet | 13:12:16 | 13:16:54 | 4m38s | 0k | 7k | 48k | 291k | **348k** |
| ✅ integrate Waves | 🟢 haiku | 13:16:54 | 13:17:03 | 0m08s | 0k | 0k | 33k | 36k | **70k** |
| ✅ events T9.04 | 🟢 haiku | 13:17:03 | 13:17:49 | 0m46s | 0k | 1k | 35k | 36k | **73k** |

### 3. ticket-run · 2026-12-22 13:26:06 to 14:16:10 · ⏱️ 50m04s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 13:26:06 | 13:26:36 | 0m30s | 4 |
| Waves | 13:26:36 | 13:38:25 | 11m49s | 9 |
| Verify | 13:38:25 | 13:55:33 | 17m07s | 2 |
| Review | 13:55:33 | 14:14:37 | 19m03s | 7 |
| Finish | 14:14:37 | 14:16:10 | 1m33s | 5 |

Tokens of this run: 0k · 102k · 1.24M · 4.13M · **5.47M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.04 | 🟢 haiku | 13:26:06 | 13:26:31 | 0m25s | 0k | 3k | 36k | 35k | **75k** |
| ✅ outline 1/3 T9.04 | 🟢 haiku | 13:26:31 | 13:26:35 | 0m04s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T9.04 | 🟢 haiku | 13:26:31 | 13:26:36 | 0m04s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 3/3 T9.04 | 🟢 haiku | 13:26:31 | 13:26:35 | 0m04s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K03 test-writer | 🔵 sonnet | 13:26:36 | 13:35:32 | 8m55s | 0k | 5k | 44k | 174k | **225k** |
| ✅ integrate Waves | 🟢 haiku | 13:35:32 | 13:35:39 | 0m06s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K04 implementer | 🔵 sonnet | 13:35:40 | 13:37:27 | 1m47s | 0k | 7k | 51k | 284k | **343k** |
| ✅ K05 implementer | 🔵 sonnet | 13:35:40 | 13:36:23 | 0m43s | 0k | 4k | 45k | 178k | **229k** |
| ✅ K06 implementer | 🔵 sonnet | 13:35:41 | 13:36:25 | 0m43s | 0k | 5k | 44k | 223k | **273k** |
| ✅ integrate Waves | 🟢 haiku | 13:37:28 | 13:37:35 | 0m07s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K07 doc-writer | 🟢 haiku | 13:37:36 | 13:38:19 | 0m43s | 0k | 9k | 61k | 364k | **434k** |
| ✅ K08 doc-writer | 🟢 haiku | 13:37:36 | 13:38:19 | 0m42s | 0k | 8k | 54k | 387k | **450k** |
| ✅ integrate Waves | 🟢 haiku | 13:38:20 | 13:38:25 | 0m05s | 0k | 0k | 32k | 34k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 13:38:25 | 13:54:14 | 15m48s | 0k | 0k | 61k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 13:54:14 | 13:55:33 | 1m18s | 0k | 1k | 33k | 34k | **69k** |
| ✅ reviewer round 1 | 🟣 opus | 13:55:33 | 13:59:00 | 3m26s | 0k | 21k | 117k | 951k | **1.09M** |
| ✅ FIX-K04+K01+K07 implementer (fix) | 🔵 sonnet | 13:59:00 | 14:00:11 | 1m10s | 0k | 1k | 35k | 119k | **156k** |
| ✅ K08 doc-writer (fix) | 🟢 haiku | 13:59:01 | 13:59:25 | 0m23s | 0k | 2k | 56k | 144k | **203k** |
| ✅ integrate Review | 🟢 haiku | 14:00:11 | 14:00:18 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 14:00:18 | 14:13:44 | 13m25s | 0k | 0k | 60k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 14:13:44 | 14:13:51 | 0m06s | 0k | 1k | 33k | 34k | **69k** |
| ✅ reviewer round 2 | 🟣 opus | 14:13:51 | 14:14:37 | 0m46s | 0k | 4k | 47k | 347k | **400k** |
| ✅ events T9.04 | 🟢 haiku | 14:14:37 | 14:14:44 | 0m06s | 0k | 1k | 33k | 35k | **70k** |
| ✅ scribe T9.04 | 🟢 haiku | 14:14:44 | 14:15:05 | 0m21s | 0k | 5k | 46k | 119k | **171k** |
| ✅ explainer T9.04 | 🔵 sonnet | 14:14:44 | 14:16:01 | 1m17s | 0k | 12k | 78k | 362k | **453k** |
| ✅ docs check T9.04 1 | 🟢 haiku | 14:16:01 | 14:16:06 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T9.04 | 🟢 haiku | 14:16:06 | 14:16:10 | 0m04s | 0k | 0k | 32k | 35k | **68k** |

### 4. ticket-run · 2026-12-22 14:37:20 to 15:00:15 · ⏱️ 22m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:37:20 | 14:38:02 | 0m42s | 4 |
| Waves | | | not run | 0 |
| Verify | 14:38:02 | 15:00:00 | 21m57s | 2 |
| Review | | | not run | 0 |
| Finish | 15:00:00 | 15:00:15 | 0m14s | 3 |

Tokens of this run: 0k · 8k · 337k · 251k · **597k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.04 | 🟢 haiku | 14:37:20 | 14:37:57 | 0m36s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T9.04 | 🟢 haiku | 14:37:57 | 14:38:01 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| ✅ outline 2/3 T9.04 | 🟢 haiku | 14:37:57 | 14:38:02 | 0m05s | 0k | 0k | 32k | 35k | **68k** |
| ✅ outline 3/3 T9.04 | 🟢 haiku | 14:37:57 | 14:38:02 | 0m05s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 14:38:02 | 14:59:53 | 21m51s | 0k | 0k | 68k | 4k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 14:59:53 | 15:00:00 | 0m06s | 0k | 1k | 33k | 34k | **69k** |
| ✅ events T9.04 | 🟢 haiku | 15:00:00 | 15:00:08 | 0m07s | 0k | 0k | 32k | 34k | **68k** |
| ✅ docs check T9.04 1 | 🟢 haiku | 15:00:08 | 15:00:12 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| 🔄 integrator finish T9.04 | 🔵 sonnet | 15:00:12 | 15:00:15 | 0m02s | 0k | 0k | 35k | 0k | **35k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| .github/workflows/package-winget-scoop.yml docs/tickets/T9.04/tests-evidences/ | The approved plan gives the workflow no `pull_request` trigger (D42), so the only proof of criteria 2 to 5 is a Windows run that can happen only after the merge. Right after the merge, start the workflow by hand (`workflow_dispatch`) and keep the run link as evidence. Consider a `pull_request` trigger limited to `packaging/winget/**` and `packaging/scoop/**` once T9.03 no longer conflicts with it. |
| .github/workflows/package-winget-scoop.yml tests/packaging/winget/workflow/test_package_winget_scoop.py | The push paths leave out `src/**`. A change to the engine that breaks the frozen Windows program installed by winget or Scoop never runs this check; only package-binaries.yml covers it, and that workflow does no install. Add `src/**` if the cost in Windows minutes is acceptable. |
| .github/workflows/package-winget-scoop.yml | 'Set up Scoop' line 128: `$LASTEXITCODE` after running a `.ps1` may be `$null`. In that case `exit $LASTEXITCODE` ends the step with code 0 before line 129 writes GITHUB_PATH. It does no harm today, because every later step puts the shims folder in PATH itself. Check `$?`, or test whether `scoop` is found, instead. In 'Install with winget', the fallback searches only `%LOCALAPPDATA%\Microsoft\WinGet\Packages`. An elevated install may use machine scope (`%ProgramFiles%\WinGet\Packages`), so search both or pass `--scope user`. |
| packaging/README.md | In the winget and Scoop Mermaid diagram, `bucket --> validate[validate with winget]` suggests winget validates the Scoop bucket. Draw the Scoop bucket going straight to the refused install and the real install. |
| packaging/winget/manifest.py | `sha256` hashes with `iter(lambda: ...)` and a literal 1 MiB, while `ScoopManifest.sha256` uses a `CHUNK_BYTES` ClassVar and a plain loop, because K05 judged the lambda to be a nested function. Make both the same. |
| .github/workflows/README.md | The overview still says four workflows (K08). Update the count while the page is being edited. |
| packaging/winget/manifest.py | In the docstring of `_installer_text` (line 123), add a `Notes:` bullet that says why `ArchiveBinariesDependOnPath: true` is written. The frozen `hscaffold.exe` needs its DLLs and `lib/` beside it, so winget must put the install folder on the path instead of making a symlink. Today only packaging/README.md gives the reason. Owner: K04. |
| .github/workflows/package-winget-scoop.yml | Now that the manifest sets `ArchiveBinariesDependOnPath`, winget makes no symlink in `Links`, so the fallback search of the `Packages` folder (lines 115-120) is the path the step really takes. Add a short comment, or make that search the main path, so the next reader does not think `Links` is expected to work. Owner: K05. |
