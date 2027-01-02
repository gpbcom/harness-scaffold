# 🎫 T9.09: Technical documentation and guides to write a pack or an adapter, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T11-04 Technical documentation](../../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md)
- [📌 REQ-T11-05 Guides to write a language pack or an adapter](../../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📌 REQ-T01-06 The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T08-01 Credentials in the operating system's keyring](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)
- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-19 18:13 | Plan written: 15 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-19 18:18 | Plan fixed: 15 tasks, 3 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-19 18:40 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-19 19:37 | Integrate (Waves) | runner | ✅ 7 integrated, 0 blocked, not committed |
| 2026-12-19 19:37 | Wave 1: 7 of 7 tasks done | workers | ✅ |
| 2026-12-19 19:37 | Wave 2: 7 of 7 tasks done | workers | ✅ |
| 2026-12-19 19:37 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 19:37 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-19 19:37 | Verify 1 | verifier | ✅ passed |
| 2026-12-19 19:37 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 5 follow-ups |
| 2026-12-19 19:37 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 19:37 | Stopped: checks failing. Open: ruff check tests/contract/guide/test_adapter.py: --> tests/contract/guide/test_adapter.py:1:1 | workflow | ❌ |
| 2026-12-19 19:37 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T9.09 continues it | workflow | ⚠️ |
| 2026-12-19 20:14 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-19 20:14 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-19 20:14 | Verify 2 | verifier | ✅ passed |
| 2026-12-19 20:14 | Review continued: 1 blocking finding(s) of the previous run to confirm | reviewer | 🔁 |
| 2026-12-19 20:14 | Review 1 (confirm fixes) | reviewer | ✅ 0 blocking, 2 follow-ups |
| 2026-12-19 20:14 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-19 20:36 | The person reviewed the code and approved the push | 👤 person | 🟢 |
| 2026-12-19 20:50 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-19 20:50 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| docs/technical/architecture.md docs/technical/layout.md | The `module` layer row and the tree list the features setup, adoption, lifecycle, spec, ticket, board, rule and qa, but src/hscaffold/module/ also has `telemetry/`. Add it, or word the list as examples. |
| docs/technical/architecture.md docs/technical/layout.md docs/technical/configuration.md docs/technical/coding-rules.md docs/technical/interfaces/language-pack.md docs/technical/interfaces/git-host.md docs/technical/guides/pack.md docs/technical/README.md | About 50 links in site pages point relatively at `../specs/...`, `../../specs/...` or `../README.md`. mkdocs leaves all of those out of the site (exclude_docs), so they break on the published site, even though `--strict` passes. README step 6 says that site pages use absolute develop URLs because docs/specs/ is not part of the site. Use absolute URLs, as index.md, ai-tool.md and adapter.md already do, or correct the README. T9.10's release link check may catch this too. |
| docs/technical/guides/adapter.md | The paragraph after the tool.py block opens with 'Two things the adapter's code does not show' but lists three (the scopes, the reasoning-level and turn-limit lacks, the contract checks). Fix the count. |
| tests/layout/README.md | 'Each has its title and its diagram' about TestTechnicalPages is wrong: only architecture.md is tested for a Mermaid diagram. Reword it. |
| tests/contract/guide/test_pack.py | `_sample` takes an `install_package` parameter it never uses, and `test_the_sample_pack_is_listed_and_loaded_under_the_name_sample` repeats `_sample`'s body. Drop the parameter and reuse the helper. The class attributes could be `ClassVar` like those of test_adapter.py. |
| docs/tickets/T9.09/PROGRESS.md | The guide now says that whether a third-party adapter may name its own credential is an open point. That point is not yet in the assumptions of PROGRESS.md, and nothing in docs/specs/07-questions/ asks it. Add one assumption line: credential names are the closed CredentialName set, and an adapter uses one of them. The explainer can also note it in IMPLEMENTATION.md. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.09` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-19 17:58:11 |
| 🕒 Last activity | 2026-12-19 20:51:09 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h52m57s** |
| 🤖 Time with agents working (sum of runs) | 2h10m26s |
| ⏸️ Time between runs (approvals, fixes) | 42m31s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **20.33M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 33k · 68k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 233k | 2.35M | 10.27M | **12.86M** |
| 🔵 sonnet | 0k | 60k | 527k | 2.86M | **3.45M** |
| 🟣 opus | 0k | 132k | 421k | 3.47M | **4.03M** |
| **All models** | 0k | 425k | 3.30M | 16.60M | **20.33M** |

### 1. ticket-plan · 2026-12-19 17:58:11 to 18:18:22 · ⏱️ 20m10s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 17:58:11 | 18:03:01 | 4m49s | 3 |
| Check | 18:03:02 | 18:03:23 | 0m20s | 1 |
| Plan | 18:03:24 | 18:13:10 | 9m46s | 1 |
| Write | 18:13:10 | 18:18:22 | 5m11s | 5 |

Tokens of this run: 0k · 124k · 494k · 1.83M · **2.45M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.09 | 🟢 haiku | 17:58:11 | 17:59:19 | 1m08s | 0k | 0k | 31k | 34k | **66k** |
| ✅ claim T9.09 | 🟢 haiku | 17:59:21 | 18:01:22 | 2m01s | 0k | 0k | 32k | 34k | **66k** |
| ✅ ticket-writer T9.09 | 🔵 sonnet | 18:01:23 | 18:03:01 | 1m37s | 0k | 7k | 63k | 428k | **500k** |
| ✅ check TICKET.md T9.09 | 🟢 haiku | 18:03:02 | 18:03:23 | 0m20s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T9.09 | 🟣 opus | 18:03:24 | 18:13:10 | 9m46s | 0k | 73k | 157k | 825k | **1.06M** |
| ✅ plan.py write T9.09 | 🟢 haiku | 18:13:10 | 18:13:15 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T9.09 | 🟢 haiku | 18:13:17 | 18:13:48 | 0m30s | 0k | 1k | 33k | 35k | **70k** |
| ✅ planner fix T9.09 | 🟣 opus | 18:13:49 | 18:17:59 | 4m09s | 0k | 38k | 72k | 305k | **416k** |
| ✅ plan.py write fix T9.09 | 🟢 haiku | 18:17:59 | 18:18:04 | 0m04s | 0k | 0k | 3k | 63k | **67k** |
| ✅ check PLAN.md fix T9.09 | 🟢 haiku | 18:18:06 | 18:18:22 | 0m15s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2026-12-19 18:40:52 to 19:38:01 · ⏱️ 57m09s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 18:40:52 | 18:44:20 | 3m27s | 4 |
| Waves | 18:44:22 | 19:02:25 | 18m03s | 19 |
| Verify | 19:02:26 | 19:15:19 | 12m52s | 2 |
| Review | 19:15:20 | 19:37:24 | 22m03s | 5 |
| Finish | 19:37:24 | 19:38:01 | 0m37s | 2 |

Tokens of this run: 0k · 257k · 1.80M · 13.26M · **15.32M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.09 | 🟢 haiku | 18:40:52 | 18:41:57 | 1m04s | 0k | 3k | 36k | 36k | **75k** |
| ✅ outline 1/3 T9.09 | 🟢 haiku | 18:41:58 | 18:43:03 | 1m05s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 2/3 T9.09 | 🟢 haiku | 18:41:58 | 18:44:13 | 2m15s | 0k | 1k | 32k | 34k | **69k** |
| ✅ outline 3/3 T9.09 | 🟢 haiku | 18:41:58 | 18:44:20 | 2m22s | 0k | 1k | 33k | 34k | **69k** |
| ✅ K01 test-writer | 🔵 sonnet | 18:44:22 | 18:48:39 | 4m16s | 0k | 10k | 51k | 333k | **394k** |
| ✅ K02 test-writer | 🔵 sonnet | 18:44:23 | 18:48:15 | 3m52s | 0k | 4k | 39k | 167k | **212k** |
| ✅ K03 test-writer | 🔵 sonnet | 18:44:24 | 18:50:52 | 6m28s | 0k | 9k | 52k | 447k | **509k** |
| ✅ K04 test-writer | 🔵 sonnet | 18:44:25 | 18:46:35 | 2m10s | 0k | 1k | 36k | 163k | **201k** |
| ✅ K05 test-writer | 🔵 sonnet | 18:44:25 | 18:48:19 | 3m53s | 0k | 6k | 49k | 317k | **373k** |
| ✅ K06 test-writer | 🔵 sonnet | 18:44:26 | 18:48:12 | 3m45s | 0k | 3k | 44k | 269k | **318k** |
| ✅ K07 test-writer | 🔵 sonnet | 18:44:27 | 18:51:45 | 7m17s | 0k | 7k | 51k | 390k | **449k** |
| ✅ integrate Waves | 🟢 haiku | 18:51:49 | 18:53:22 | 1m33s | 0k | 0k | 33k | 35k | **68k** |
| ❌ K08 doc-writer | 🟢 haiku | 18:53:24 | 18:54:43 | 1m19s | 0k | 12k | 68k | 561k | **642k** |
| ✅ K09 doc-writer | 🟢 haiku | 18:53:24 | 18:55:09 | 1m44s | 0k | 13k | 74k | 854k | **943k** |
| ✅ K10 doc-writer | 🟢 haiku | 18:53:25 | 18:55:44 | 2m19s | 0k | 20k | 88k | 1.00M | **1.11M** |
| ✅ K11 doc-writer | 🟢 haiku | 18:53:25 | 18:55:27 | 2m01s | 0k | 18k | 76k | 932k | **1.03M** |
| ✅ K12 doc-writer | 🟢 haiku | 18:53:26 | 18:56:01 | 2m35s | 0k | 19k | 76k | 725k | **821k** |
| ✅ K13 doc-writer | 🟢 haiku | 18:53:26 | 18:59:00 | 5m33s | 0k | 40k | 125k | 1.73M | **1.89M** |
| ✅ K15 doc-writer | 🟢 haiku | 18:53:27 | 18:56:20 | 2m53s | 0k | 23k | 101k | 1.62M | **1.75M** |
| ✅ K08 doc-writer | 🟢 haiku | 18:59:02 | 19:00:24 | 1m22s | 0k | 13k | 68k | 711k | **794k** |
| ✅ integrate Waves | 🟢 haiku | 19:00:25 | 19:00:55 | 0m29s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K14 doc-writer | 🟢 haiku | 19:00:56 | 19:02:11 | 1m14s | 0k | 10k | 53k | 343k | **407k** |
| ✅ integrate Waves | 🟢 haiku | 19:02:14 | 19:02:25 | 0m11s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 19:02:26 | 19:15:02 | 12m35s | 0k | 0k | 62k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 19:15:04 | 19:15:19 | 0m15s | 0k | 1k | 34k | 35k | **72k** |
| ✅ reviewer round 1 | 🟣 opus | 19:15:20 | 19:17:47 | 2m26s | 0k | 14k | 131k | 1.94M | **2.08M** |
| ✅ FIX-K13+K07 doc-writer (fix) | 🟢 haiku | 19:17:47 | 19:18:47 | 1m00s | 0k | 3k | 49k | 267k | **320k** |
| ✅ integrate Review | 🟢 haiku | 19:22:24 | 19:22:34 | 0m10s | 0k | 0k | 33k | 35k | **69k** |
| ✅ verifier after review 1 | 🟢 haiku | 19:22:35 | 19:37:08 | 14m32s | 0k | 0k | 73k | 0k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 19:37:08 | 19:37:24 | 0m15s | 0k | 2k | 34k | 35k | **72k** |
| ✅ events T9.09 | 🟢 haiku | 19:37:24 | 19:37:32 | 0m07s | 0k | 1k | 34k | 36k | **72k** |
| ✅ scribe T9.09 | 🟢 haiku | 19:37:33 | 19:38:01 | 0m28s | 0k | 4k | 52k | 86k | **143k** |

### 3. ticket-run · 2026-12-19 19:38:19 to 20:16:33 · ⏱️ 38m13s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 19:38:19 | 19:41:26 | 3m06s | 4 |
| Waves | | | not run | 0 |
| Verify | 19:41:27 | 20:14:00 | 32m33s | 6 |
| Review | 20:14:00 | 20:14:47 | 0m47s | 1 |
| Finish | 20:14:47 | 20:16:33 | 1m45s | 5 |

Tokens of this run: 0k · 33k · 671k · 1.22M · **1.93M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.09 | 🟢 haiku | 19:38:19 | 19:40:28 | 2m08s | 0k | 4k | 36k | 35k | **76k** |
| ✅ outline 1/3 T9.09 | 🟢 haiku | 19:40:29 | 19:40:36 | 0m07s | 0k | 1k | 32k | 34k | **67k** |
| ✅ outline 2/3 T9.09 | 🟢 haiku | 19:40:29 | 19:41:26 | 0m57s | 0k | 0k | 32k | 34k | **67k** |
| ✅ outline 3/3 T9.09 | 🟢 haiku | 19:40:29 | 19:41:18 | 0m49s | 0k | 1k | 32k | 34k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 19:41:27 | 20:00:25 | 18m58s | 0k | 0k | 67k | 4k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 20:00:26 | 20:00:43 | 0m17s | 0k | 2k | 33k | 34k | **70k** |
| ✅ K07 test-writer (fix) | 🔵 sonnet | 20:00:44 | 20:01:01 | 0m17s | 0k | 0k | 33k | 79k | **114k** |
| ✅ integrate Verify | 🟢 haiku | 20:01:06 | 20:01:17 | 0m11s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 20:01:18 | 20:13:48 | 12m29s | 0k | 0k | 65k | 4k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 20:13:50 | 20:14:00 | 0m10s | 0k | 2k | 33k | 34k | **69k** |
| ✅ reviewer round 1 | 🟣 opus | 20:14:00 | 20:14:47 | 0m47s | 0k | 4k | 60k | 407k | **472k** |
| ✅ events T9.09 | 🟢 haiku | 20:14:47 | 20:15:00 | 0m12s | 0k | 0k | 32k | 34k | **68k** |
| ✅ scribe T9.09 | 🟢 haiku | 20:15:01 | 20:16:12 | 1m10s | 0k | 4k | 46k | 118k | **169k** |
| ✅ explainer T9.09 | 🔵 sonnet | 20:15:01 | 20:16:01 | 1m00s | 0k | 8k | 68k | 260k | **337k** |
| ✅ docs check T9.09 1 | 🟢 haiku | 20:16:17 | 20:16:26 | 0m08s | 0k | 0k | 31k | 34k | **66k** |
| ✅ timings T9.09 | 🟢 haiku | 20:16:27 | 20:16:33 | 0m05s | 0k | 0k | 32k | 34k | **66k** |

### 4. ticket-run · 2026-12-19 20:36:15 to 20:51:09 · ⏱️ 14m53s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 20:36:15 | 20:37:09 | 0m53s | 4 |
| Waves | | | not run | 0 |
| Verify | 20:37:10 | 20:50:40 | 13m30s | 2 |
| Review | | | not run | 0 |
| Finish | 20:50:40 | 20:51:09 | 0m28s | 3 |

Tokens of this run: 0k · 10k · 335k · 289k · **635k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.09 | 🟢 haiku | 20:36:15 | 20:36:49 | 0m33s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T9.09 | 🟢 haiku | 20:36:49 | 20:37:02 | 0m12s | 0k | 0k | 33k | 35k | **69k** |
| ✅ outline 2/3 T9.09 | 🟢 haiku | 20:36:49 | 20:36:56 | 0m06s | 0k | 0k | 33k | 35k | **69k** |
| ✅ outline 3/3 T9.09 | 🟢 haiku | 20:36:49 | 20:37:09 | 0m19s | 0k | 1k | 33k | 35k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 20:37:10 | 20:50:27 | 13m17s | 0k | 0k | 65k | 43k | **109k** |
| ✅ verdict page 0 | 🟢 haiku | 20:50:30 | 20:50:40 | 0m09s | 0k | 1k | 33k | 34k | **70k** |
| ✅ events T9.09 | 🟢 haiku | 20:50:40 | 20:50:51 | 0m11s | 0k | 0k | 32k | 35k | **68k** |
| ✅ docs check T9.09 1 | 🟢 haiku | 20:50:54 | 20:51:05 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| 🔄 integrator finish T9.09 | 🔵 sonnet | 20:51:07 | 20:51:09 | 0m01s | 0k | 0k | 34k | 0k | **35k** |
<!-- /timings -->
