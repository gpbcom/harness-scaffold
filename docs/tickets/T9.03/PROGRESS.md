# 🎫 T9.03: Homebrew tap, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-03 Homebrew tap](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)
- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [📌 REQ-T10-07 One release pipeline for every channel](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [🏗️ Repository layout](../../technical/layout.md)
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-22 12:30 | Plan written: 7 tasks, 3 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-22 12:58 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-22 13:48 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-22 13:48 | Wave 1: 3 of 3 tasks done | workers | ✅ |
| 2026-12-22 13:48 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-22 13:48 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-22 13:48 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-22 13:48 | Verify 1 | verifier | ✅ passed |
| 2026-12-22 13:48 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 3 follow-ups |
| 2026-12-22 13:48 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-22 13:48 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 0 follow-ups |
| 2026-12-22 13:48 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-22 14:32 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-22 14:32 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| packaging/homebrew/hscaffold.rb.template tests/packaging/homebrew/formula/test_text.py | The explicit `version "$version"` line may be reported by `brew audit` as "version X is redundant with version scanned from URL", because the archive names `hscaffold-<v>-<platform>.tar.gz` and the `/v<v>/` path both contain the version. Read the audit output of the first package-homebrew run. If it is reported, remove the line from the template and the `version "..."` case from test_the_formula_holds_its_fixed_lines. The URLs still carry the version, so AC1 holds. Owning tasks: K04 and K01. |
| packaging/homebrew/formula.py packaging/homebrew/README.md | The class Notes and the README say that "the release pipeline runs this file by path with uv run --no-project python". No pipeline does this yet, because publishing is T9.07. Say that the release pipeline of T9.07 will run it, or that it is written to be run by path. Owning tasks: K04 and K06. |
| packaging/homebrew/formula.py | The ruff-check and ruff-format evidence lists only the five test files. checks.py did not lint the new packaging/homebrew/formula.py, while CI runs `ruff check .` and `ruff format --check .` over it. Run both on the file before the push, or let checks.py include packaging/. Owning task: K04. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.03` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-22 12:18:13 |
| 🕒 Last activity | 2026-12-22 14:32:37 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h14m23s** |
| 🤖 Time with agents working (sum of runs) | 1h18m22s |
| ⏸️ Time between runs (approvals, fixes) | 56m01s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **7.19M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 38k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 47k | 1.23M | 1.88M | **3.16M** |
| 🔵 sonnet | 0k | 42k | 434k | 1.89M | **2.36M** |
| 🟣 opus | 0k | 69k | 235k | 1.36M | **1.67M** |
| **All models** | 0k | 158k | 1.90M | 5.13M | **7.19M** |

### 1. ticket-plan · 2026-12-22 12:18:13 to 12:30:11 · ⏱️ 11m57s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 12:18:13 | 12:21:25 | 3m11s | 3 |
| Check | 12:21:25 | 12:22:30 | 1m04s | 1 |
| Plan | 12:22:30 | 12:29:54 | 7m23s | 1 |
| Write | 12:29:54 | 12:30:11 | 0m16s | 2 |

Tokens of this run: 0k · 57k · 335k · 989k · **1.38M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.03 | 🟢 haiku | 12:18:13 | 12:19:20 | 1m06s | 0k | 0k | 33k | 35k | **69k** |
| ✅ claim T9.03 | 🟢 haiku | 12:19:20 | 12:20:20 | 0m59s | 0k | 0k | 33k | 35k | **69k** |
| ✅ ticket-writer T9.03 | 🔵 sonnet | 12:20:20 | 12:21:25 | 1m04s | 0k | 5k | 70k | 391k | **468k** |
| ✅ check TICKET.md T9.03 | 🟢 haiku | 12:21:25 | 12:22:30 | 1m04s | 0k | 0k | 33k | 35k | **69k** |
| ✅ planner T9.03 | 🟣 opus | 12:22:30 | 12:29:54 | 7m23s | 0k | 48k | 97k | 419k | **566k** |
| ✅ plan.py write T9.03 | 🟢 haiku | 12:29:54 | 12:29:57 | 0m03s | 0k | 0k | 32k | 35k | **68k** |
| ✅ check PLAN.md T9.03 | 🟢 haiku | 12:29:57 | 12:30:11 | 0m13s | 0k | 1k | 34k | 35k | **71k** |

### 2. ticket-run · 2026-12-22 12:59:20 to 13:50:11 · ⏱️ 50m50s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:59:20 | 13:02:24 | 3m04s | 4 |
| Waves | 13:02:25 | 13:13:23 | 10m58s | 10 |
| Verify | 13:13:23 | 13:26:47 | 13m24s | 2 |
| Review | 13:26:47 | 13:48:54 | 22m07s | 6 |
| Finish | 13:48:54 | 13:50:11 | 1m16s | 5 |

Tokens of this run: 0k · 91k · 1.23M · 3.86M · **5.17M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.03 | 🟢 haiku | 12:59:20 | 13:01:08 | 1m48s | 0k | 3k | 37k | 37k | **77k** |
| ✅ outline 1/3 T9.03 | 🟢 haiku | 13:01:08 | 13:02:24 | 1m16s | 0k | 0k | 33k | 36k | **70k** |
| ✅ outline 2/3 T9.03 | 🟢 haiku | 13:01:08 | 13:01:24 | 0m15s | 0k | 0k | 33k | 36k | **70k** |
| ✅ outline 3/3 T9.03 | 🟢 haiku | 13:01:08 | 13:01:24 | 0m16s | 0k | 0k | 33k | 36k | **70k** |
| ✅ K01 test-writer | 🔵 sonnet | 13:02:25 | 13:04:34 | 2m09s | 0k | 8k | 49k | 240k | **298k** |
| ✅ K02 test-writer | 🔵 sonnet | 13:02:25 | 13:07:46 | 5m20s | 0k | 5k | 45k | 321k | **372k** |
| ✅ K03 test-writer | 🔵 sonnet | 13:02:26 | 13:05:42 | 3m15s | 0k | 4k | 43k | 176k | **224k** |
| ✅ integrate Waves | 🟢 haiku | 13:07:46 | 13:08:10 | 0m23s | 0k | 0k | 33k | 36k | **70k** |
| ✅ K04 implementer | 🔵 sonnet | 13:08:11 | 13:08:57 | 0m46s | 0k | 5k | 46k | 229k | **281k** |
| ✅ K05 implementer | 🔵 sonnet | 13:08:12 | 13:09:05 | 0m53s | 0k | 1k | 37k | 167k | **207k** |
| ✅ integrate Waves | 🟢 haiku | 13:09:06 | 13:09:15 | 0m09s | 0k | 0k | 33k | 36k | **70k** |
| ✅ K06 doc-writer | 🟢 haiku | 13:09:16 | 13:13:06 | 3m49s | 0k | 9k | 60k | 440k | **511k** |
| ✅ K07 doc-writer | 🟢 haiku | 13:09:18 | 13:11:44 | 2m26s | 0k | 8k | 62k | 427k | **498k** |
| ✅ integrate Waves | 🟢 haiku | 13:13:06 | 13:13:23 | 0m17s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 13:13:23 | 13:26:40 | 13m16s | 0k | 0k | 68k | 4k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 13:26:40 | 13:26:47 | 0m07s | 0k | 1k | 34k | 35k | **72k** |
| ✅ reviewer round 1 | 🟣 opus | 13:26:47 | 13:29:40 | 2m52s | 0k | 18k | 89k | 778k | **886k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 13:29:41 | 13:31:45 | 2m03s | 0k | 0k | 34k | 81k | **117k** |
| ✅ integrate Review | 🟢 haiku | 13:31:45 | 13:31:52 | 0m07s | 0k | 0k | 33k | 35k | **70k** |
| ✅ verifier after review 1 | 🟢 haiku | 13:31:52 | 13:48:27 | 16m34s | 0k | 0k | 74k | 0k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 13:48:27 | 13:48:35 | 0m07s | 0k | 1k | 37k | 32k | **71k** |
| ✅ reviewer round 2 | 🟣 opus | 13:48:35 | 13:48:54 | 0m19s | 0k | 1k | 47k | 164k | **214k** |
| ✅ events T9.03 | 🟢 haiku | 13:48:54 | 13:49:01 | 0m06s | 0k | 1k | 34k | 36k | **72k** |
| ✅ scribe T9.03 | 🟢 haiku | 13:49:01 | 13:49:16 | 0m15s | 0k | 3k | 46k | 79k | **129k** |
| ✅ explainer T9.03 | 🔵 sonnet | 13:49:01 | 13:50:02 | 1m01s | 0k | 9k | 70k | 277k | **357k** |
| ✅ docs check T9.03 1 | 🟢 haiku | 13:50:02 | 13:50:06 | 0m04s | 0k | 0k | 33k | 35k | **69k** |
| ✅ timings T9.03 | 🟢 haiku | 13:50:06 | 13:50:11 | 0m04s | 0k | 0k | 33k | 35k | **69k** |

### 3. ticket-run · 2026-12-22 14:17:03 to 14:32:37 · ⏱️ 15m34s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:17:03 | 14:18:17 | 1m13s | 4 |
| Waves | | | not run | 0 |
| Verify | 14:18:17 | 14:32:23 | 14m06s | 2 |
| Review | | | not run | 0 |
| Finish | 14:32:23 | 14:32:37 | 0m14s | 3 |

Tokens of this run: 0k · 9k · 339k · 284k · **633k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.03 | 🟢 haiku | 14:17:03 | 14:17:36 | 0m32s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T9.03 | 🟢 haiku | 14:17:36 | 14:18:08 | 0m32s | 0k | 0k | 32k | 35k | **68k** |
| ✅ outline 2/3 T9.03 | 🟢 haiku | 14:17:36 | 14:18:08 | 0m32s | 0k | 0k | 32k | 35k | **68k** |
| ✅ outline 3/3 T9.03 | 🟢 haiku | 14:17:36 | 14:18:17 | 0m40s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 14:18:17 | 14:32:15 | 13m58s | 0k | 0k | 71k | 38k | **110k** |
| ✅ verdict page 0 | 🟢 haiku | 14:32:15 | 14:32:23 | 0m07s | 0k | 1k | 33k | 34k | **69k** |
| ✅ events T9.03 | 🟢 haiku | 14:32:23 | 14:32:31 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ docs check T9.03 1 | 🟢 haiku | 14:32:31 | 14:32:35 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| 🔄 integrator finish T9.03 | 🔵 sonnet | 14:32:35 | 14:32:37 | 0m02s | 0k | 0k | 35k | 0k | **35k** |
<!-- /timings -->
