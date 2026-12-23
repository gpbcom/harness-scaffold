# 🎫 T9.02: PyPI package, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-02 PyPI package](../../specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📜 D8 Apache-2.0 licence](../../specs/06-decisions/vision/d8-apache-2-licence.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-19 18:13 | Plan written: 14 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-19 18:40 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-19 22:13 | Integrate (Waves) | runner | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-19 22:13 | Wave 1: 6 of 6 tasks done | workers | ✅ |
| 2026-12-19 22:13 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-19 22:13 | Wave 2: 5 of 5 tasks done | workers | ✅ |
| 2026-12-19 22:13 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-19 22:13 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-19 22:13 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 22:13 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 22:13 | Verify 1 | verifier | ❌ 3 failures |
| 2026-12-19 22:13 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-19 22:13 | Verify: 3 problem(s) reported by finished tasks sent to their owners: tests/packaging/pypi/test_metadata.py, tests/packaging/pypi/test_build.py, tests/packaging/pypi/test_metadata.py | workers | 🔁 |
| 2026-12-19 22:13 | Verify: 1 blocking file(s) sent to their owners: tests/packaging/pypi/test_build.py | workers | 🔁 |
| 2026-12-19 22:13 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 22:13 | Verify 2 | verifier | ❌ 2 failures |
| 2026-12-19 22:13 | Verify 3 | verifier | ✅ passed |
| 2026-12-19 22:13 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 6 follow-ups |
| 2026-12-19 22:13 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 22:13 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 2 follow-ups |
| 2026-12-19 22:13 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-21 09:00 | The person reviewed the code and approved the push | 👤 person | 🟢 |
| 2026-12-21 09:29 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-21 09:29 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| .github/workflows/README.md | Number the package-pypi sections 10 to 13. Say five workflows in the Status note and the Overview, or fold the 'Status (T9.02)' blockquote into the first one after the merge. |
| packaging/README.md | Add `pypi/` with metadata.py, index.py, environment.py and sample.py, one comment each, to the Structure tree. |
| .github/workflows/package-pypi.yml tests/packaging/pypi/test_workflow.py | Compare the printed version with the build job's version output, for example `hscaffold --version | grep -F "$VERSION"`. |
| .github/workflows/package-pypi.yml | After the merge, dispatch package-pypi by hand with publish off and keep the run as evidence. Optionally add a paths-filtered pull_request trigger, as package-binaries.yml has. |
| tests/packaging/pypi/test_build.py | Move the `dist` fixture to tests/packaging/pypi/conftest.py as a class- or module-scoped fixture. |
| .github/workflows/package-pypi.yml | Pin the publish action to a release tag or a commit SHA. |
| .github/workflows/README.md | The Mermaid diagram of 'How it works' still draws ptest[test-index] -->|tag| ppypi[pypi] and leaves out the new test-install job. Add a node such as ptest --> pinst[test-install, contents: read] -->|tag| ppypi. Section 12 says the pypi job runs 'with the same permissions', but it now follows 11b, where test-install has contents: read only. Name the permissions outright (contents: read, id-token: write). Renumber 11b and the duplicated 9 so the sections run in order. |
| .github/workflows/package-pypi.yml tests/packaging/pypi/test_workflow.py | In test-install, add `--only-binary :all:` to `uvx pip download` so the step never builds an sdist from the test index. Also drop `actions/checkout` or set `persist-credentials: false`: the step only needs uv, and a checked-out GITHUB_TOKEN is not needed. Extend the install-step assertions to match. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.02` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-19 17:58:11 |
| 🕒 Last activity | 2026-12-21 09:30:23 |
| ⏱️ **Overall ticket time** (first start to last activity) | **39h32m11s** |
| 🤖 Time with agents working (sum of runs) | 2h29m03s |
| ⏸️ Time between runs (approvals, fixes) | 37h03m08s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **14.23M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 32k · 41k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 111k | 1.63M | 3.81M | **5.55M** |
| 🔵 sonnet | 0k | 89k | 967k | 4.61M | **5.67M** |
| 🟣 opus | 0k | 95k | 280k | 2.64M | **3.01M** |
| **All models** | 0k | 295k | 2.88M | 11.06M | **14.23M** |

### 1. ticket-plan · 2026-12-19 17:58:11 to 18:14:05 · ⏱️ 15m54s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 17:58:11 | 18:01:58 | 3m46s | 3 |
| Check | 18:01:59 | 18:02:22 | 0m22s | 1 |
| Plan | 18:02:23 | 18:13:37 | 11m14s | 1 |
| Write | 18:13:37 | 18:14:05 | 0m27s | 2 |

Tokens of this run: 0k · 81k · 332k · 1.62M · **2.04M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.02 | 🟢 haiku | 17:58:11 | 17:59:22 | 1m11s | 0k | 0k | 31k | 34k | **66k** |
| ✅ claim T9.02 | 🟢 haiku | 17:59:25 | 18:01:22 | 1m56s | 0k | 0k | 32k | 34k | **67k** |
| ✅ ticket-writer T9.02 | 🔵 sonnet | 18:01:23 | 18:01:58 | 0m35s | 0k | 5k | 55k | 347k | **408k** |
| ✅ check TICKET.md T9.02 | 🟢 haiku | 18:01:59 | 18:02:22 | 0m22s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T9.02 | 🟣 opus | 18:02:23 | 18:13:37 | 11m14s | 0k | 72k | 114k | 1.10M | **1.29M** |
| ✅ plan.py write T9.02 | 🟢 haiku | 18:13:37 | 18:13:42 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T9.02 | 🟢 haiku | 18:13:44 | 18:14:05 | 0m20s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2026-12-19 20:31:57 to 22:15:36 · ⏱️ 1h43m39s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 20:31:57 | 20:32:53 | 0m56s | 4 |
| Waves | 20:32:54 | 20:44:42 | 11m48s | 18 |
| Verify | 20:44:43 | 21:43:11 | 58m28s | 18 |
| Review | 21:43:11 | 22:13:52 | 30m40s | 6 |
| Finish | 22:13:53 | 22:15:36 | 1m43s | 5 |

Tokens of this run: 0k · 203k · 2.18M · 9.07M · **11.46M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.02 | 🟢 haiku | 20:31:57 | 20:32:33 | 0m35s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/3 T9.02 | 🟢 haiku | 20:32:33 | 20:32:53 | 0m19s | 0k | 0k | 32k | 34k | **66k** |
| ✅ outline 2/3 T9.02 | 🟢 haiku | 20:32:33 | 20:32:40 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 3/3 T9.02 | 🟢 haiku | 20:32:33 | 20:32:40 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K01 test-writer | 🔵 sonnet | 20:32:54 | 20:33:58 | 1m04s | 0k | 7k | 45k | 273k | **327k** |
| ✅ K02 test-writer | 🔵 sonnet | 20:32:54 | 20:34:25 | 1m31s | 0k | 5k | 42k | 252k | **301k** |
| ✅ K03 test-writer | 🔵 sonnet | 20:32:54 | 20:33:33 | 0m38s | 0k | 4k | 42k | 211k | **257k** |
| ✅ K04 test-writer | 🔵 sonnet | 20:32:55 | 20:34:40 | 1m44s | 0k | 4k | 41k | 248k | **293k** |
| ✅ K05 test-writer | 🔵 sonnet | 20:32:55 | 20:33:57 | 1m02s | 0k | 4k | 41k | 212k | **258k** |
| ✅ K06 test-writer | 🔵 sonnet | 20:32:56 | 20:39:03 | 6m07s | 0k | 7k | 45k | 175k | **228k** |
| ✅ integrate Waves | 🟢 haiku | 20:39:04 | 20:39:16 | 0m12s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K08 implementer | 🔵 sonnet | 20:39:17 | 20:41:10 | 1m53s | 0k | 7k | 49k | 287k | **344k** |
| ✅ K09 implementer | 🔵 sonnet | 20:39:17 | 20:40:50 | 1m33s | 0k | 3k | 40k | 252k | **295k** |
| ✅ K10 implementer | 🔵 sonnet | 20:39:18 | 20:39:54 | 0m35s | 0k | 3k | 40k | 212k | **257k** |
| ✅ K11 implementer | 🔵 sonnet | 20:39:18 | 20:40:29 | 1m11s | 0k | 3k | 40k | 211k | **256k** |
| ✅ K12 implementer | 🔵 sonnet | 20:39:19 | 20:41:09 | 1m49s | 0k | 4k | 47k | 182k | **234k** |
| ✅ integrate Waves | 🟢 haiku | 20:41:14 | 20:41:27 | 0m13s | 0k | 0k | 32k | 34k | **66k** |
| ✅ K07 implementer | 🔵 sonnet | 20:41:28 | 20:41:53 | 0m25s | 0k | 1k | 36k | 162k | **200k** |
| ✅ K14 doc-writer | 🟢 haiku | 20:41:29 | 20:43:01 | 1m32s | 0k | 15k | 62k | 587k | **665k** |
| ✅ integrate Waves | 🟢 haiku | 20:43:02 | 20:43:11 | 0m08s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K13 doc-writer | 🟢 haiku | 20:43:12 | 20:44:32 | 1m19s | 0k | 12k | 60k | 551k | **624k** |
| ✅ integrate Waves | 🟢 haiku | 20:44:33 | 20:44:42 | 0m08s | 0k | 0k | 31k | 34k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 20:44:43 | 21:00:48 | 16m04s | 0k | 0k | 62k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 21:00:48 | 21:01:31 | 0m42s | 0k | 4k | 35k | 34k | **73k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 21:01:32 | 21:07:25 | 5m52s | 0k | 2k | 37k | 208k | **248k** |
| ❌ K01 test-writer (fix) | 🔵 sonnet | 21:01:33 | 21:11:37 | 10m04s | 0k | 1k | 34k | 158k | **194k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 21:01:33 | 21:12:34 | 11m01s | 0k | 1k | 38k | 169k | **208k** |
| ✅ integrate Verify | 🟢 haiku | 21:12:35 | 21:20:12 | 7m37s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 21:20:14 | 21:20:46 | 0m31s | 0k | 1k | 37k | 118k | **156k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 21:20:15 | 21:21:53 | 1m38s | 0k | 1k | 36k | 161k | **199k** |
| ✅ integrate Verify | 🟢 haiku | 21:21:57 | 21:22:09 | 0m12s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 21:22:11 | 21:22:37 | 0m25s | 0k | 1k | 35k | 200k | **237k** |
| ✅ integrate Verify | 🟢 haiku | 21:22:38 | 21:22:47 | 0m09s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 2 | 🟢 haiku | 21:22:48 | 21:23:05 | 0m16s | 0k | 2k | 38k | 32k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 21:23:05 | 21:23:20 | 0m14s | 0k | 3k | 34k | 33k | **71k** |
| ✅ K14 doc-writer (fix) | 🟢 haiku | 21:23:21 | 21:25:33 | 2m12s | 0k | 20k | 76k | 606k | **702k** |
| ✅ K13 doc-writer (fix) | 🟢 haiku | 21:23:21 | 21:26:00 | 2m38s | 0k | 14k | 66k | 691k | **772k** |
| ✅ integrate Verify | 🟢 haiku | 21:26:01 | 21:26:11 | 0m09s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 3 | 🟢 haiku | 21:26:11 | 21:42:58 | 16m46s | 0k | 0k | 36k | 32k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 21:42:59 | 21:43:11 | 0m11s | 0k | 2k | 35k | 31k | **69k** |
| ✅ reviewer round 1 | 🟣 opus | 21:43:11 | 21:45:44 | 2m32s | 0k | 15k | 111k | 1.04M | **1.16M** |
| ✅ FIX-K12+K06+K14 implementer (fix) | 🔵 sonnet | 21:45:45 | 21:56:24 | 10m39s | 0k | 4k | 48k | 178k | **231k** |
| ✅ integrate Review | 🟢 haiku | 21:56:25 | 21:56:40 | 0m15s | 0k | 0k | 31k | 34k | **66k** |
| ✅ verifier after review 1 | 🟢 haiku | 21:56:41 | 22:12:31 | 15m50s | 0k | 0k | 59k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 22:12:33 | 22:12:46 | 0m13s | 0k | 2k | 33k | 34k | **69k** |
| ✅ reviewer round 2 | 🟣 opus | 22:12:46 | 22:13:52 | 1m06s | 0k | 6k | 54k | 499k | **559k** |
| ✅ events T9.02 | 🟢 haiku | 22:13:53 | 22:14:02 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ scribe T9.02 | 🟢 haiku | 22:14:05 | 22:14:32 | 0m27s | 0k | 4k | 46k | 117k | **168k** |
| ✅ explainer T9.02 | 🔵 sonnet | 22:14:05 | 22:15:21 | 1m16s | 0k | 10k | 69k | 337k | **417k** |
| ✅ docs check T9.02 1 | 🟢 haiku | 22:15:21 | 22:15:29 | 0m08s | 0k | 0k | 31k | 34k | **66k** |
| ✅ timings T9.02 | 🟢 haiku | 22:15:31 | 22:15:36 | 0m05s | 0k | 0k | 31k | 34k | **66k** |

### 3. ticket-run · 2026-12-21 09:00:53 to 09:30:23 · ⏱️ 29m29s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 09:00:53 | 09:06:19 | 5m25s | 4 |
| Waves | | | not run | 0 |
| Verify | 09:06:19 | 09:29:20 | 23m00s | 2 |
| Review | | | not run | 0 |
| Finish | 09:29:20 | 09:30:23 | 1m02s | 5 |

Tokens of this run: 0k · 10k · 364k · 367k · **742k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.02 | 🟢 haiku | 09:00:53 | 09:03:43 | 2m49s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T9.02 | 🟢 haiku | 09:03:43 | 09:05:26 | 1m43s | 0k | 0k | 33k | 35k | **69k** |
| ✅ outline 2/3 T9.02 | 🟢 haiku | 09:03:43 | 09:04:26 | 0m43s | 0k | 0k | 33k | 35k | **69k** |
| ✅ outline 3/3 T9.02 | 🟢 haiku | 09:03:43 | 09:06:19 | 2m36s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 09:06:19 | 09:29:01 | 22m41s | 0k | 0k | 63k | 9k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 09:29:01 | 09:29:20 | 0m19s | 0k | 1k | 33k | 35k | **70k** |
| ✅ events T9.02 | 🟢 haiku | 09:29:20 | 09:29:28 | 0m08s | 0k | 0k | 32k | 35k | **68k** |
| ✅ docs check T9.02 1 | 🟢 haiku | 09:29:28 | 09:29:37 | 0m08s | 0k | 0k | 32k | 35k | **68k** |
| ✅ explainer T9.02 (fix links) | 🔵 sonnet | 09:29:37 | 09:30:12 | 0m34s | 0k | 0k | 32k | 40k | **73k** |
| ✅ docs check T9.02 2 | 🟢 haiku | 09:30:12 | 09:30:20 | 0m08s | 0k | 0k | 3k | 64k | **68k** |
| 🔄 integrator finish T9.02 | 🔵 sonnet | 09:30:20 | 09:30:23 | 0m02s | 0k | 0k | 29k | 5k | **35k** |
<!-- /timings -->
