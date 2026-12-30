# 🎫 T9.41: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md)
- [📜 D61](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [🗃️ E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)
- [📌 REQ-T01-07: Packs from a Git repository, versioned, signed and pinned](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)
- [📝 UC-F3-09: Install a pack from a Git repository](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md)
- [📏 BR-F3-08: Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔌 I-T01-02 harness.yaml schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
|---|---|---|---|
| 2026-12-29 12:52 | Plan written: 19 tasks, 7 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-30 23:54 | Integrate (Waves) | runner | ✅ 8 integrated, 0 blocked, not committed |
| 2026-12-30 23:54 | Wave 1: 8 of 8 tasks done | workers | ✅ |
| 2026-12-30 23:54 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-30 23:54 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-30 23:54 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-30 23:54 | Wave 4: 1 blocking file(s) sent to their owners: tests/module/lifecycle/workflow/preview/test_preview.py | workers | 🔁 |
| 2026-12-30 23:54 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-30 23:54 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-30 23:54 | Wave 5: 2 of 2 tasks done | workers | ✅ |
| 2026-12-30 23:54 | Wave 6: 2 of 2 tasks done | workers | ✅ |
| 2026-12-30 23:54 | Wave 7: 1 of 1 tasks done | workers | ✅ |
| 2026-12-30 23:54 | Verify 1 (1 not applicable) | verifier | ❌ 2 failures |
| 2026-12-30 23:54 | Verify: K01, K02 blocked by each other's files, merged into one fixer | workers | 🪢 |
| 2026-12-30 23:54 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-30 23:54 | Verify 2 (1 not applicable) | verifier | ✅ passed |
| 2026-12-30 23:54 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 5 follow-ups |
| 2026-12-30 23:54 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-30 23:54 | Review fix 1: 2 README(s) the fixes changed pass readmes.py check | runner | ✅ |
| 2026-12-30 23:54 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 0 follow-ups |
| 2026-12-30 23:54 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-31 00:27 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-31 00:27 | Verify 1 (1 not applicable) | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
|---|---|
| `src/hscaffold/extension/registry/source/source.py`, `src/hscaffold/model/extension/registry/source/pin/pin.py` | E-F3-04 gives the lock's licence as "the licence the pack states, or `not stated`". The approved plan writes no licence key for a pack that states none (D47, unchanged lock bytes), so an older pin and a 'not stated' pin cannot be told apart. Settle it in the specification or in a later ticket. |
| `src/hscaffold/extension/registry/source/index/index.py` | `_verify` reads `.git/HEAD` with no `OSError` handler. An unexpected checkout layout would escape `PackWithdrawalCheck`, which catches only `SEPackSourceError`. Turn that `OSError` into `SEPackSourceIndexUnsignedError` or `SEPackSourceIndexError`. |
| `src/hscaffold/extension/registry/source/source.py`, `src/hscaffold/extension/registry/source/repository/repository.py` | K13 refuses an index checkout whose HEAD is symbolic: a branch with the same name as the tag is cloned instead of the tag, and no signature covers it. The pack install path (`PackSource._fetch`, then clone, then `signature_of`) has the same gap, which was already on `develop`. Open a ticket to apply the same check to packs. |
| `src/hscaffold/module/lifecycle/doctor/withdrawal/withdrawal.py` | `PackWithdrawalCheck.checks(config)` is async and takes a config. `DoctorSection.checks()` is sync and takes no argument. The plan pinned this, and K17 recorded it. Later, rename the method or give both a shared base. |
| `src/hscaffold/model/core/config/harness/pack/index/index.py`, `src/hscaffold/extension/registry/source/repository/repository.py` | A `packs.index` tag that starts with `-` is accepted, and `git verify-tag --raw <tag>` and `git cat-file tag <tag>` would read it as an option. The value comes from the person's own `harness.yaml`, so the risk is low. Refuse a leading `-` in the tag, or pass `--` to those calls. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.41` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-29 12:07:53 |
| 🕒 Last activity | 2026-12-31 00:27:35 |
| ⏱️ **Overall ticket time** (first start to last activity) | **36h19m42s** |
| 🤖 Time with agents working (sum of runs) | 3h34m17s |
| ⏸️ Time between runs (approvals, fixes) | 32h45m25s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **23.14M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 32k · 45k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 83k | 1.52M | 3.70M | **5.30M** |
| 🔵 sonnet | 0k | 240k | 1.82M | 10.35M | **12.41M** |
| 🟣 opus | 0k | 107k | 345k | 4.98M | **5.43M** |
| **All models** | 0k | 430k | 3.68M | 19.02M | **23.14M** |

### 1. ticket-plan · 2026-12-29 12:07:53 to 12:53:06 · ⏱️ 45m13s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 12:07:53 | 12:15:03 | 7m10s | 3 |
| Check | 12:15:03 | 12:16:19 | 1m15s | 1 |
| Plan | 12:16:19 | 12:52:28 | 36m08s | 3 |
| Write | 12:52:28 | 12:53:06 | 0m37s | 2 |

Tokens of this run: 0k · 100k · 436k · 2.51M · **3.05M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.41 | 🟢 haiku | 12:07:53 | 12:07:59 | 0m06s | 0k | 0k | 31k | 33k | **65k** |
| ✅ claim T9.41 | 🟢 haiku | 12:08:00 | 12:09:57 | 1m57s | 0k | 0k | 31k | 33k | **65k** |
| ✅ ticket-writer T9.41 | 🔵 sonnet | 12:10:03 | 12:15:03 | 5m00s | 0k | 11k | 126k | 592k | **730k** |
| ✅ check TICKET.md T9.41 | 🟢 haiku | 12:15:03 | 12:16:19 | 1m15s | 0k | 0k | 31k | 34k | **66k** |
| ✅ planner T9.41 | 🟣 opus | 12:16:19 | 12:26:20 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ planner T9.41 | 🟣 opus | 12:26:20 | 12:36:20 | 10m00s | 0k | 0k | 0k | 0k | **0k** |
| ✅ planner T9.41 | 🟣 opus | 12:36:20 | 12:52:28 | 16m08s | 0k | 85k | 150k | 1.75M | **1.99M** |
| ✅ plan.py write T9.41 | 🟢 haiku | 12:52:28 | 12:52:32 | 0m04s | 0k | 0k | 31k | 34k | **66k** |
| ✅ check PLAN.md T9.41 | 🟢 haiku | 12:52:33 | 12:53:06 | 0m32s | 0k | 1k | 33k | 34k | **69k** |

### 2. ticket-run · 2026-12-30 21:36:31 to 23:57:40 · ⏱️ 2h21m08s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 21:36:31 | 21:37:19 | 0m47s | 2 |
| Waves | 21:37:20 | 22:24:15 | 46m55s | 29 |
| Verify | 22:24:15 | 23:21:32 | 57m16s | 8 |
| Review | 23:21:32 | 23:54:00 | 32m27s | 8 |
| Finish | 23:54:00 | 23:57:40 | 3m39s | 5 |

Tokens of this run: 0k · 318k · 2.98M · 16.30M · **19.59M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.41 | 🟢 haiku | 21:36:31 | 21:37:05 | 0m34s | 0k | 3k | 39k | 32k | **75k** |
| ✅ outline 1/1 T9.41 | 🟢 haiku | 21:37:06 | 21:37:19 | 0m13s | 0k | 4k | 35k | 34k | **74k** |
| ✅ K01 test-writer | 🔵 sonnet | 21:37:20 | 21:41:22 | 4m02s | 0k | 16k | 69k | 249k | **335k** |
| ✅ K02 test-writer | 🔵 sonnet | 21:37:21 | 21:41:10 | 3m49s | 0k | 11k | 80k | 461k | **554k** |
| ✅ K03 test-writer | 🔵 sonnet | 21:37:21 | 21:41:28 | 4m06s | 0k | 13k | 68k | 508k | **590k** |
| ✅ K04 test-writer | 🔵 sonnet | 21:37:22 | 21:41:25 | 4m03s | 0k | 15k | 76k | 399k | **491k** |
| ✅ K05 test-writer | 🔵 sonnet | 21:37:23 | 21:41:58 | 4m35s | 0k | 16k | 93k | 766k | **875k** |
| ✅ K06 test-writer | 🔵 sonnet | 21:37:24 | 21:38:47 | 1m23s | 0k | 10k | 118k | 708k | **838k** |
| ✅ K07 test-writer | 🔵 sonnet | 21:37:25 | 21:38:13 | 0m47s | 0k | 6k | 56k | 296k | **358k** |
| ✅ K08 test-writer | 🔵 sonnet | 21:37:26 | 21:41:59 | 4m32s | 0k | 17k | 107k | 989k | **1.11M** |
| ✅ integrate Waves | 🟢 haiku | 21:41:59 | 21:42:09 | 0m10s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K09 implementer | 🔵 sonnet | 21:42:10 | 21:48:41 | 6m31s | 0k | 6k | 52k | 292k | **351k** |
| ✅ K12 implementer | 🔵 sonnet | 21:42:11 | 21:47:33 | 5m22s | 0k | 8k | 59k | 358k | **426k** |
| ✅ integrate Waves | 🟢 haiku | 21:48:41 | 21:48:47 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K10 implementer | 🔵 sonnet | 21:48:48 | 21:56:01 | 7m13s | 0k | 10k | 62k | 247k | **320k** |
| ✅ K11 implementer | 🔵 sonnet | 21:48:49 | 21:56:35 | 7m46s | 0k | 12k | 71k | 481k | **565k** |
| ✅ integrate Waves | 🟢 haiku | 21:56:35 | 21:56:41 | 0m06s | 0k | 0k | 35k | 31k | **67k** |
| ✅ K13 implementer | 🔵 sonnet | 21:56:43 | 22:04:21 | 7m38s | 0k | 13k | 74k | 624k | **712k** |
| ❌ K16 implementer | 🔵 sonnet | 21:56:43 | 22:01:51 | 5m07s | 0k | 3k | 54k | 235k | **292k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 22:04:22 | 22:04:42 | 0m19s | 0k | 1k | 44k | 129k | **175k** |
| ✅ integrate Waves | 🟢 haiku | 22:04:44 | 22:04:50 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K16 implementer | 🔵 sonnet | 22:04:52 | 22:10:23 | 5m31s | 0k | 2k | 45k | 180k | **228k** |
| ✅ integrate Waves | 🟢 haiku | 22:10:23 | 22:10:30 | 0m06s | 0k | 0k | 35k | 31k | **67k** |
| ✅ K14 implementer | 🔵 sonnet | 22:10:31 | 22:18:02 | 7m30s | 0k | 9k | 72k | 374k | **456k** |
| ✅ K17 implementer | 🔵 sonnet | 22:10:32 | 22:16:29 | 5m56s | 0k | 6k | 72k | 460k | **539k** |
| ✅ integrate Waves | 🟢 haiku | 22:18:02 | 22:18:09 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K15 implementer | 🔵 sonnet | 22:18:11 | 22:22:56 | 4m45s | 0k | 2k | 50k | 197k | **250k** |
| ✅ K18 doc-writer | 🟢 haiku | 22:18:11 | 22:19:53 | 1m41s | 0k | 18k | 87k | 1.22M | **1.32M** |
| ✅ integrate Waves | 🟢 haiku | 22:22:57 | 22:23:03 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K19 doc-writer | 🟢 haiku | 22:23:04 | 22:24:10 | 1m05s | 0k | 10k | 69k | 856k | **936k** |
| ✅ integrate Waves | 🟢 haiku | 22:24:10 | 22:24:15 | 0m04s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 22:24:15 | 22:52:51 | 28m35s | 0k | 1k | 69k | 0k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 22:52:51 | 22:53:02 | 0m11s | 0k | 3k | 33k | 33k | **71k** |
| ❌ K01 test-writer (fix) | 🔵 sonnet | 22:53:03 | 22:53:29 | 0m25s | 0k | 2k | 48k | 177k | **228k** |
| ❌ K02 test-writer (fix) | 🔵 sonnet | 22:53:04 | 22:54:10 | 1m06s | 0k | 3k | 51k | 300k | **355k** |
| ✅ FIX-K01+K02 test-writer (fix) | 🔵 sonnet | 22:54:12 | 22:54:48 | 0m36s | 0k | 2k | 48k | 196k | **248k** |
| ✅ integrate Verify | 🟢 haiku | 22:54:49 | 22:54:54 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 2 | 🟢 haiku | 22:54:55 | 23:21:21 | 26m26s | 0k | 0k | 59k | 9k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 23:21:23 | 23:21:32 | 0m09s | 0k | 2k | 33k | 33k | **69k** |
| ✅ reviewer round 1 | 🟣 opus | 23:21:32 | 23:25:10 | 3m37s | 0k | 18k | 142k | 3.01M | **3.18M** |
| ✅ K18 doc-writer (fix) | 🟢 haiku | 23:25:11 | 23:25:50 | 0m39s | 0k | 5k | 60k | 429k | **495k** |
| ✅ integrate Review | 🟢 haiku | 23:25:51 | 23:25:55 | 0m04s | 0k | 0k | 31k | 33k | **66k** |
| ✅ READMEs of review fix 1 | 🟢 haiku | 23:25:55 | 23:26:04 | 0m08s | 0k | 2k | 33k | 34k | **70k** |
| ✅ readmes.py check after review fix 1 | 🟢 haiku | 23:26:04 | 23:26:08 | 0m03s | 0k | 0k | 31k | 33k | **65k** |
| ✅ verifier after review 1 | 🟢 haiku | 23:26:09 | 23:53:16 | 27m07s | 0k | 0k | 64k | 4k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 23:53:17 | 23:53:26 | 0m08s | 0k | 2k | 36k | 30k | **69k** |
| ✅ reviewer round 2 | 🟣 opus | 23:53:26 | 23:54:00 | 0m33s | 0k | 2k | 52k | 212k | **267k** |
| ✅ events T9.41 | 🟢 haiku | 23:54:00 | 23:54:09 | 0m08s | 0k | 2k | 34k | 34k | **71k** |
| ✅ scribe T9.41 | 🟢 haiku | 23:54:11 | 23:54:30 | 0m19s | 0k | 4k | 45k | 160k | **210k** |
| ✅ explainer T9.41 | 🔵 sonnet | 23:54:11 | 23:57:30 | 3m19s | 0k | 35k | 177k | 1.09M | **1.30M** |
| ✅ docs check T9.41 1 | 🟢 haiku | 23:57:30 | 23:57:34 | 0m03s | 0k | 0k | 31k | 33k | **65k** |
| ✅ timings T9.41 | 🟢 haiku | 23:57:35 | 23:57:40 | 0m04s | 0k | 0k | 31k | 33k | **66k** |

### 3. ticket-run · 2026-12-30 23:59:40 to 00:27:35 · ⏱️ 27m54s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 23:59:40 | 00:00:23 | 0m42s | 2 |
| Waves | | | not run | 0 |
| Verify | 00:00:23 | 00:27:12 | 26m48s | 2 |
| Review | | | not run | 0 |
| Finish | 00:27:12 | 00:27:35 | 0m22s | 3 |

Tokens of this run: 0k · 12k · 273k · 207k · **492k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.41 | 🟢 haiku | 23:59:40 | 00:00:09 | 0m29s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/1 T9.41 | 🟢 haiku | 00:00:10 | 00:00:23 | 0m13s | 0k | 4k | 34k | 33k | **72k** |
| ✅ verifier round 1 | 🟢 haiku | 00:00:23 | 00:27:02 | 26m38s | 0k | 0k | 64k | 4k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 00:27:02 | 00:27:12 | 0m09s | 0k | 2k | 36k | 30k | **69k** |
| ✅ events T9.41 | 🟢 haiku | 00:27:12 | 00:27:22 | 0m09s | 0k | 0k | 31k | 34k | **66k** |
| ✅ docs check T9.41 1 | 🟢 haiku | 00:27:25 | 00:27:29 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| 🔄 integrator finish T9.41 | 🔵 sonnet | 00:27:30 | 00:27:35 | 0m04s | 0k | 0k | 39k | 34k | **74k** |
<!-- /timings -->
