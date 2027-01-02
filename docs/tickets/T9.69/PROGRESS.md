# 🎫 T9.69: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T11-08](../../specs/03-technical/t11-documentation/requirements/req-t11-08-the-readme-links-the-user-manual.md)
- [📌 REQ-T11-09](../../specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md)
- [📌 REQ-T11-10](../../specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md)
- [📌 REQ-T11-01: README in the shape of the source project's](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md)
- [📌 REQ-T11-06: The head-to-head against BMAD and OpenSpec](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)
- [📌 REQ-T10-07: One release pipeline for every channel](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)
- [📜 D64: Promotion](../../specs/06-decisions/distribution/d64-promotion.md)
- [📜 D65: The first published release is 1.0.0, with every P9 epic](../../specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)
- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md)
- [Accessibility](../../specs/05-non-functional/accessibility.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
|---|---|---|---|
| 2027-01-01 15:43 | Plan written: 14 tasks, 3 waves | ticket-plan | ⏳ Awaiting approval |
| 2027-01-01 17:09 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2027-01-01 17:09 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2027-01-01 17:09 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2027-01-01 17:09 | Wave 2: 4 of 4 tasks done | workers | ✅ |
| 2027-01-01 17:09 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2027-01-01 17:09 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2027-01-01 17:09 | Verify 1 | verifier | ✅ passed |
| 2027-01-01 17:09 | Review 1 (full) | reviewer | ✅ 0 blocking, 6 follow-ups |
| 2027-01-01 17:09 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2027-01-01 17:12 | Start held: T9.69 has a live ticket-run: wait for it, never start it twice. A run stopped by hand is recorded with progress.py stop --run <run id>. | start rule | ⛔ |
| 2027-01-01 17:16 | Push approved after the code review | 👤 person | 🟢 |
| 2027-01-01 17:16 | Verify 1 (push mode) | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `tests/ci/release/probe/probe.py` `.github/workflows/release.yml` `tests/ci/release/probe/test_probe.py` `tests/ci/release/workflow/test_benchmark.py` `tests/packaging/release/workflow/test_build.py` | The benchmark gate probes about 437 distinct source URLs of `docs/benchmark/benchmark.yaml` one after the other. Each silent one costs up to 3 x 10 s plus 2 x 2 s, and the job has a 10-minute timeout. If the job is cancelled by its timeout, it names no problem. Sites that refuse a non-browser User-Agent (403), and github.com rate limits on runner IPs, would also stop every release. Time the first real dry run. If it comes near the limit, probe in a small thread pool or raise `timeout-minutes`, and decide (in the spec) whether a 403 or 429 from a vendor page counts as "does not answer". Owner: K09, K12. |
| `tests/ci/release/link/test_check.py` | Move the module-level `SITE_URL` and `RELEASES_URL` into ClassVar attributes of `TestPublishedLinks`, as the other new test files do. The convention scanner does not reach `tests/ci`, so nothing fails today. Owner: K05. |
| `tests/layout/README.md` | List the new `tests/layout/documentation/readme/promotion/` classes (`TestReadmeHeader`, `TestReadmeDocumentation`, `TestReadmeNextStep`, `TestReadmePromotionProse`) and the home page's new demo-link test in the file table and its diagram. The README claims nothing false, but it is incomplete. Owner: K01/K02 (the file is outside the plan). |
| `.github/workflows/README.md` | Add the jobs `demo`, `benchmark` and `links` to the job list of `release.yml` (line 47 and section 15), and the `video` input and the Screencast and Video steps to section 16 of `docs-site.yml`. The list was already missing `site`, `publish-site` and `test-site` before this ticket. Owner: the ticket that holds the file. |
| `.github/workflows/release.yml` | Before T9.70, run one release dry run and one site test tag. This confirms that `demo.yml` renders from the tag's commit, that `docs-site.yml` finds the same-run artifact `screencast`, and that the benchmark gate stops on a stale page within its timeout. This ticket proves these only by the workflow tests and the check tests. Owner: K12. |
| `README.md` | The Quick start's install-channel marks still read "coming with the 1.0 release", while the new marks read "coming with the 1.0.0 release". Align them when the Quick start is next touched. Owner: K13. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.69` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2027-01-01 15:29:12 |
| 🕒 Last activity | 2027-01-01 17:17:42 |
| ⏱️ **Overall ticket time** (first start to last activity) | **1h48m30s** |
| 🤖 Time with agents working (sum of runs) | 1h19m15s |
| ⏸️ Time between runs (approvals, fixes) | 29m14s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **14.89M** |
| 📦 Context of a step's first call (smallest · median · largest) | 32k · 33k · 44k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 45k | 1.06M | 1.73M | **2.83M** |
| 🔵 sonnet | 0k | 116k | 1.01M | 5.03M | **6.15M** |
| 🟣 opus | 0k | 106k | 331k | 5.47M | **5.90M** |
| **All models** | 0k | 268k | 2.40M | 12.22M | **14.89M** |

### 1. ticket-plan · 2027-01-01 15:29:12 to 15:44:03 · ⏱️ 14m51s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 15:29:12 | 15:31:08 | 1m56s | 3 |
| Check | 15:31:08 | 15:31:28 | 0m19s | 1 |
| Plan | 15:31:30 | 15:43:44 | 12m14s | 1 |
| Write | 15:43:44 | 15:44:03 | 0m18s | 2 |

Tokens of this run: 0k · 100k · 451k · 3.62M · **4.17M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.69 | 🟢 haiku | 15:29:12 | 15:29:18 | 0m06s | 0k | 0k | 36k | 32k | **69k** |
| ✅ claim T9.69 | 🟢 haiku | 15:29:20 | 15:29:25 | 0m05s | 0k | 0k | 33k | 35k | **69k** |
| ✅ ticket-writer T9.69 | 🔵 sonnet | 15:29:26 | 15:31:08 | 1m42s | 0k | 9k | 92k | 303k | **404k** |
| ✅ check TICKET.md T9.69 | 🟢 haiku | 15:31:08 | 15:31:28 | 0m19s | 0k | 0k | 33k | 35k | **70k** |
| ✅ planner T9.69 | 🟣 opus | 15:31:30 | 15:43:44 | 12m14s | 0k | 87k | 185k | 3.14M | **3.42M** |
| ✅ plan.py write T9.69 | 🟢 haiku | 15:43:44 | 15:43:48 | 0m03s | 0k | 0k | 35k | 32k | **68k** |
| ✅ check PLAN.md T9.69 | 🟢 haiku | 15:43:48 | 15:44:03 | 0m14s | 0k | 1k | 34k | 36k | **72k** |

### 2. ticket-run · 2027-01-01 15:50:06 to 15:51:04 · ⏱️ 0m58s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:50:06 | 15:51:04 | 0m58s | 3 |
| Waves | | | not run | 0 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 5k · 71k · 146k · **223k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.69 | 🟢 haiku | 15:50:06 | 15:50:23 | 0m17s | 0k | 1k | 35k | 36k | **74k** |
| ✅ gate T9.69 | 🟢 haiku | 15:50:24 | 15:50:39 | 0m15s | 0k | 1k | 35k | 36k | **74k** |
| ✅ gate T9.69 | 🟢 haiku | 15:50:42 | 15:51:04 | 0m22s | 0k | 1k | 0k | 72k | **74k** |

### 3. ticket-run · 2027-01-01 16:12:12 to 17:11:53 · ⏱️ 59m40s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 16:12:12 | 16:12:56 | 0m44s | 2 |
| Waves | 16:12:58 | 16:27:52 | 14m54s | 19 |
| Verify | 16:27:52 | 17:05:45 | 37m52s | 2 |
| Review | 17:05:45 | 17:09:07 | 3m22s | 1 |
| Finish | 17:09:08 | 17:11:53 | 2m44s | 5 |

Tokens of this run: 0k · 153k · 1.63M · 8.24M · **10.03M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.69 | 🟢 haiku | 16:12:12 | 16:12:48 | 0m36s | 0k | 3k | 40k | 33k | **77k** |
| ✅ outline 1/1 T9.69 | 🟢 haiku | 16:12:49 | 16:12:56 | 0m07s | 0k | 2k | 34k | 35k | **72k** |
| ✅ K01 test-writer | 🔵 sonnet | 16:12:58 | 16:17:59 | 5m01s | 0k | 10k | 75k | 300k | **386k** |
| ✅ K02 test-writer | 🔵 sonnet | 16:12:58 | 16:13:28 | 0m29s | 0k | 2k | 39k | 166k | **208k** |
| ✅ K03 test-writer | 🔵 sonnet | 16:12:59 | 16:17:22 | 4m22s | 0k | 6k | 50k | 283k | **340k** |
| ✅ K04 test-writer | 🔵 sonnet | 16:13:00 | 16:17:44 | 4m43s | 0k | 9k | 59k | 410k | **479k** |
| ✅ K05 test-writer | 🔵 sonnet | 16:13:02 | 16:17:21 | 4m19s | 0k | 7k | 74k | 512k | **594k** |
| ✅ K06 test-writer | 🔵 sonnet | 16:13:03 | 16:17:34 | 4m30s | 0k | 5k | 54k | 302k | **362k** |
| ✅ K07 test-writer | 🔵 sonnet | 16:13:04 | 16:18:55 | 5m51s | 0k | 10k | 79k | 519k | **609k** |
| ✅ K08 test-writer | 🔵 sonnet | 16:13:05 | 16:18:18 | 5m12s | 0k | 5k | 74k | 484k | **565k** |
| ✅ integrate Waves | 🟢 haiku | 16:19:00 | 16:19:18 | 0m18s | 0k | 0k | 36k | 32k | **69k** |
| ✅ stale waits wave 2 | 🟢 haiku | 16:19:18 | 16:19:22 | 0m03s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K09 implementer | 🔵 sonnet | 16:19:24 | 16:22:51 | 3m27s | 0k | 5k | 47k | 172k | **225k** |
| ✅ K12 implementer | 🔵 sonnet | 16:19:24 | 16:21:50 | 2m25s | 0k | 5k | 70k | 407k | **483k** |
| ✅ K13 doc-writer | 🟢 haiku | 16:19:26 | 16:20:15 | 0m49s | 0k | 4k | 55k | 372k | **432k** |
| ✅ K14 doc-writer | 🟢 haiku | 16:19:27 | 16:19:51 | 0m24s | 0k | 1k | 39k | 251k | **293k** |
| ✅ integrate Waves | 🟢 haiku | 16:22:55 | 16:23:06 | 0m10s | 0k | 0k | 33k | 35k | **69k** |
| ✅ stale waits wave 3 | 🟢 haiku | 16:23:06 | 16:23:10 | 0m03s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K10 implementer | 🔵 sonnet | 16:23:11 | 16:27:40 | 4m28s | 0k | 5k | 53k | 280k | **339k** |
| ✅ K11 implementer | 🔵 sonnet | 16:23:12 | 16:25:52 | 2m39s | 0k | 5k | 55k | 238k | **299k** |
| ✅ integrate Waves | 🟢 haiku | 16:27:44 | 16:27:52 | 0m07s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 16:27:52 | 17:05:32 | 37m40s | 0k | 0k | 72k | 0k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 17:05:33 | 17:05:45 | 0m11s | 0k | 3k | 38k | 32k | **74k** |
| ✅ reviewer round 1 | 🟣 opus | 17:05:45 | 17:09:07 | 3m22s | 0k | 18k | 146k | 2.32M | **2.49M** |
| ✅ events T9.69 | 🟢 haiku | 17:09:08 | 17:09:14 | 0m06s | 0k | 1k | 34k | 35k | **71k** |
| ✅ scribe T9.69 | 🟢 haiku | 17:09:14 | 17:09:41 | 0m26s | 0k | 6k | 55k | 190k | **252k** |
| ✅ explainer T9.69 | 🔵 sonnet | 17:09:14 | 17:11:44 | 2m29s | 0k | 26k | 146k | 644k | **816k** |
| ✅ docs check T9.69 1 | 🟢 haiku | 17:11:44 | 17:11:48 | 0m04s | 0k | 0k | 33k | 35k | **68k** |
| ✅ timings T9.69 | 🟢 haiku | 17:11:49 | 17:11:53 | 0m03s | 0k | 0k | 33k | 35k | **69k** |

### 4. ticket-run · 2027-01-01 17:13:56 to 17:17:42 · ⏱️ 3m46s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 17:13:56 | 17:14:32 | 0m36s | 2 |
| Waves | | | not run | 0 |
| Verify | 17:14:32 | 17:16:28 | 1m55s | 2 |
| Review | | | not run | 0 |
| Finish | 17:16:28 | 17:17:42 | 1m13s | 3 |

Tokens of this run: 0k · 9k · 243k · 210k · **463k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.69 | 🟢 haiku | 17:13:56 | 17:14:24 | 0m28s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/1 T9.69 | 🟢 haiku | 17:14:24 | 17:14:32 | 0m07s | 0k | 2k | 33k | 35k | **71k** |
| ✅ verifier round 1 | 🟢 haiku | 17:14:32 | 17:16:17 | 1m45s | 0k | 0k | 37k | 34k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 17:16:19 | 17:16:28 | 0m08s | 0k | 1k | 33k | 35k | **70k** |
| ✅ events T9.69 | 🟢 haiku | 17:16:28 | 17:16:39 | 0m10s | 0k | 0k | 32k | 35k | **68k** |
| ✅ docs check T9.69 1 | 🟢 haiku | 17:16:41 | 17:16:45 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| 🔄 integrator finish T9.69 | 🔵 sonnet | 17:16:46 | 17:17:42 | 0m56s | 0k | 0k | 35k | 0k | **35k** |
<!-- /timings -->
