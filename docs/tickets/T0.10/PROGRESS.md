# 🎫 T0.10: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)
- [📜 D17](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T01-05: Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [📌 REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
<!-- /ticket:specs -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| docs/tickets/T0.10/tests-evidences/ | Every test that judges the frozen binary (the ten tests of tests/packaging/freeze/test_frozen_binary.py, which cover criteria 1, 3 and 4) shows as skipped in tests-evidences/pytest.txt (10 skipped). No run against a real build/freeze is recorded, so the freeze job on the pull request will be their first run. Before merging, confirm that the `freeze` job passes on all three runners. Because the PR changes .github/workflows/, a person merges it anyway. If a local freeze was run (K07), record its HSCAFFOLD_FROZEN_BUILD pytest output as evidence. |
| tests/packaging/freeze/test_frozen_binary.py | pyproject.toml declares no entry points yet, so both the frozen listing and the Python listing are empty for every kind. The comparison would still pass if the frozen build could read no dist-info at all. Today `--version` only proves this indirectly, through PackageVersion. Once the first first-party pack declares an entry point (later phases), the test becomes meaningful. Consider adding an assertion that the frozen build sees the harness-scaffold distribution itself. Owning task: K02. |
| tests/packaging/freeze/test_freeze_job.py | `Step` and `Job` are type aliases at module level. The module-level scanner accepts them, but they do not follow the `<Name>T` exception. Either move them into the class or rename them and record the gap in the scanner. Owning task: K03. |
| packaging/README.md | The Overview says the entry scripts import 'the engine's command line and its registry, and nothing else'. registry_listing_entry.py also imports LogSetup and SecretMask from hscaffold.terminal. Reword the sentence. Owning task: K09. |
| packaging/freeze/freeze_setup.py | `_metadata` fails with a bare IndexError on `names[0]` when no dist-info is listed. Log at ERROR and raise a clear SE error naming the cause instead (for example, a missing `--no-editable` sync). `_executables` has two statements and does not log. Owning task: K07. |
| .claude/skills/readme/templates/README.md docs/tickets/LESSONS.md | The readme skill template still holds the source project's AGPL-3.0 badge and 'AI-native ERP' footer, which is where the blocking finding came from. Adapt the template to Harness-Scaffold and record the lesson. checks.py's ruff evidence also covered only the tests files and not packaging/freeze/*.py, although CI runs `ruff check .` over packaging/. Both are outside this ticket's scope. |
| .github/workflows/README.md | Line 100, the paragraph under the code graph, is one line of about 230 characters, while the rest of the page wraps at 120. Wrap it to match. Owning task: K09. |

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-04 13:25 | Plan written: 9 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-04 13:41 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-04 15:01 | Fixer added .github/workflows/.graphify/GRAPH_REPORT.md to K09 | doc-writer | ➕ added |
| 2026-12-04 15:01 | Fixer added .github/workflows/.graphify/graph.svg to K09 | doc-writer | ➕ added |
| 2026-12-04 15:04 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-04 15:04 | Wave 1: 4 of 4 tasks done | workers | ✅ |
| 2026-12-04 15:04 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-04 15:04 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-04 15:04 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-04 15:04 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-04 15:04 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-04 15:04 | Verify 1 (1 not applicable) | verifier | ✅ passed |
| 2026-12-04 15:04 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 6 follow-ups |
| 2026-12-04 15:04 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-04 15:04 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2026-12-04 15:04 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-04 15:47 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-04 15:47 | Verify 1 (1 not applicable) | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T0.10` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-04 13:17:04 |
| 🕒 Last activity | 2026-12-04 15:48:16 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h31m11s** |
| 🤖 Time with agents working (sum of runs) | 24m42s |
| ⏸️ Time between runs (approvals, fixes) | 2h06m29s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **7.96M** |
| 📦 Context of a step's first call (smallest · median · largest) | 28k · 30k · 57k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 68k | 955k | 2.14M | **3.17M** |
| 🔵 sonnet | 0k | 53k | 493k | 2.54M | **3.09M** |
| 🟣 opus | 0k | 64k | 219k | 1.42M | **1.70M** |
| **All models** | 0k | 186k | 1.67M | 6.11M | **7.96M** |

### 1. ticket-plan · 2026-12-04 13:17:04 to 13:25:16 · ⏱️ 8m12s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 13:17:04 | 13:17:51 | 0m47s | 2 |
| Check | 13:17:52 | 13:17:56 | 0m04s | 1 |
| Plan | 13:17:56 | 13:23:42 | 5m45s | 1 |
| Write | 13:23:42 | 13:25:16 | 1m34s | 2 |

Tokens of this run: 0k · 78k · 321k · 835k · **1.24M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T0.10 | 🟢 haiku | 13:17:04 | 13:17:19 | 0m14s | 0k | 0k | 31k | 28k | **60k** |
| ✅ ticket-writer T0.10 | 🔵 sonnet | 13:17:20 | 13:17:51 | 0m31s | 0k | 5k | 59k | 298k | **363k** |
| ✅ check TICKET.md T0.10 | 🟢 haiku | 13:17:52 | 13:17:56 | 0m04s | 0k | 0k | 28k | 31k | **60k** |
| ✅ planner T0.10 | 🟣 opus | 13:17:56 | 13:23:42 | 5m45s | 0k | 42k | 82k | 330k | **455k** |
| ✅ scribe T0.10 | 🟢 haiku | 13:23:42 | 13:25:03 | 1m20s | 0k | 27k | 87k | 117k | **232k** |
| ✅ check PLAN.md T0.10 | 🟢 haiku | 13:25:03 | 13:25:16 | 0m13s | 0k | 1k | 32k | 29k | **63k** |

### 2. ticket-run · 2026-12-04 14:50:15 to 15:05:44 · ⏱️ 15m29s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:50:15 | 14:50:38 | 0m22s | 4 |
| Waves | 14:50:38 | 14:54:41 | 4m03s | 13 |
| Verify | 14:54:42 | 14:57:50 | 3m08s | 1 |
| Review | 14:57:50 | 15:04:09 | 6m18s | 5 |
| Finish | 15:04:09 | 15:05:44 | 1m34s | 5 |

Tokens of this run: 0k · 102k · 1.10M · 4.98M · **6.19M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T0.10 | 🟢 haiku | 14:50:15 | 14:50:32 | 0m17s | 0k | 1k | 33k | 29k | **65k** |
| ✅ outline 1/3 T0.10 | 🟢 haiku | 14:50:32 | 14:50:37 | 0m04s | 0k | 0k | 28k | 31k | **61k** |
| ✅ outline 2/3 T0.10 | 🟢 haiku | 14:50:33 | 14:50:37 | 0m04s | 0k | 0k | 28k | 31k | **61k** |
| ✅ outline 3/3 T0.10 | 🟢 haiku | 14:50:33 | 14:50:38 | 0m05s | 0k | 0k | 28k | 31k | **61k** |
| ✅ K01 test-writer | 🔵 sonnet | 14:50:38 | 14:51:24 | 0m46s | 0k | 5k | 46k | 240k | **292k** |
| ✅ K02 test-writer | 🔵 sonnet | 14:50:38 | 14:51:18 | 0m39s | 0k | 5k | 44k | 236k | **287k** |
| ✅ K03 test-writer | 🔵 sonnet | 14:50:38 | 14:51:27 | 0m48s | 0k | 6k | 44k | 232k | **284k** |
| ✅ K04 test-writer | 🔵 sonnet | 14:50:38 | 14:51:20 | 0m42s | 0k | 4k | 43k | 306k | **354k** |
| ✅ integrate Waves | 🟢 haiku | 14:51:27 | 14:51:32 | 0m04s | 0k | 0k | 28k | 31k | **61k** |
| ✅ K05 implementer | 🔵 sonnet | 14:51:32 | 14:51:47 | 0m15s | 0k | 1k | 34k | 179k | **214k** |
| ✅ K06 implementer | 🔵 sonnet | 14:51:32 | 14:52:05 | 0m33s | 0k | 4k | 40k | 239k | **284k** |
| ✅ K08 implementer | 🔵 sonnet | 14:51:32 | 14:51:46 | 0m13s | 0k | 1k | 34k | 108k | **145k** |
| ✅ integrate Waves | 🟢 haiku | 14:52:05 | 14:52:13 | 0m07s | 0k | 0k | 28k | 31k | **61k** |
| ✅ K07 implementer | 🔵 sonnet | 14:52:13 | 14:53:06 | 0m52s | 0k | 5k | 40k | 337k | **384k** |
| ✅ integrate Waves | 🟢 haiku | 14:53:06 | 14:53:13 | 0m06s | 0k | 0k | 28k | 32k | **61k** |
| ✅ K09 doc-writer | 🟢 haiku | 14:53:14 | 14:54:36 | 1m22s | 0k | 15k | 61k | 748k | **824k** |
| ✅ integrate Waves | 🟢 haiku | 14:54:36 | 14:54:41 | 0m04s | 0k | 0k | 28k | 32k | **61k** |
| ✅ verifier round 1 | 🟢 haiku | 14:54:42 | 14:57:50 | 3m08s | 0k | 0k | 33k | 64k | **99k** |
| ✅ reviewer round 1 | 🟣 opus | 14:57:50 | 15:00:50 | 2m59s | 0k | 19k | 92k | 885k | **996k** |
| ✅ K09 doc-writer (fix) | 🟢 haiku | 15:00:51 | 15:01:18 | 0m27s | 0k | 4k | 41k | 304k | **350k** |
| ✅ integrate Review | 🟢 haiku | 15:01:18 | 15:01:23 | 0m04s | 0k | 0k | 31k | 29k | **61k** |
| ✅ verifier after review 1 | 🟢 haiku | 15:01:23 | 15:03:45 | 2m21s | 0k | 0k | 28k | 36k | **65k** |
| ✅ reviewer round 2 | 🟣 opus | 15:03:45 | 15:04:09 | 0m24s | 0k | 2k | 44k | 205k | **252k** |
| ✅ events T0.10 | 🟢 haiku | 15:04:09 | 15:04:16 | 0m06s | 0k | 1k | 30k | 32k | **64k** |
| ✅ scribe T0.10 | 🟢 haiku | 15:04:16 | 15:04:36 | 0m19s | 0k | 4k | 41k | 148k | **194k** |
| ✅ explainer T0.10 | 🔵 sonnet | 15:04:16 | 15:05:35 | 1m19s | 0k | 12k | 69k | 329k | **411k** |
| ✅ docs check T0.10 1 | 🟢 haiku | 15:05:36 | 15:05:39 | 0m03s | 0k | 0k | 28k | 32k | **61k** |
| ✅ timings T0.10 | 🟢 haiku | 15:05:40 | 15:05:44 | 0m04s | 0k | 0k | 28k | 32k | **61k** |

### 3. ticket-run · 2026-12-04 15:47:15 to 15:48:16 · ⏱️ 1m01s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:47:15 | 15:47:37 | 0m22s | 4 |
| Waves | | | not run | 0 |
| Verify | 15:47:37 | 15:47:43 | 0m06s | 1 |
| Review | | | not run | 0 |
| Finish | 15:47:44 | 15:48:16 | 0m32s | 3 |

Tokens of this run: 0k · 5k · 247k · 286k · **539k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T0.10 | 🟢 haiku | 15:47:15 | 15:47:31 | 0m16s | 0k | 1k | 33k | 30k | **65k** |
| ✅ outline 1/3 T0.10 | 🟢 haiku | 15:47:32 | 15:47:36 | 0m04s | 0k | 0k | 28k | 32k | **61k** |
| ✅ outline 2/3 T0.10 | 🟢 haiku | 15:47:32 | 15:47:36 | 0m04s | 0k | 0k | 28k | 32k | **61k** |
| ✅ outline 3/3 T0.10 | 🟢 haiku | 15:47:32 | 15:47:37 | 0m05s | 0k | 0k | 28k | 32k | **61k** |
| ✅ verifier round 1 | 🟢 haiku | 15:47:37 | 15:47:43 | 0m06s | 0k | 0k | 33k | 64k | **99k** |
| ✅ events T0.10 | 🟢 haiku | 15:47:44 | 15:47:49 | 0m05s | 0k | 0k | 28k | 32k | **61k** |
| ✅ docs check T0.10 1 | 🟢 haiku | 15:47:50 | 15:47:54 | 0m03s | 0k | 0k | 28k | 32k | **61k** |
| ✅ integrator finish T0.10 | 🔵 sonnet | 15:47:54 | 15:48:16 | 0m22s | 0k | 0k | 34k | 31k | **67k** |
<!-- /timings -->
