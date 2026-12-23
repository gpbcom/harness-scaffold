# 🎫 T2.03: TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T02-03 TypeScript pack](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md#statement)
- [📜 D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice)
- [📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md#statement)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations)
- [📌 REQ-T02-03](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md#tests)
- [📌 REQ-T02-03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)
- [📌 REQ-T02-05 Variants of a pack for other tools](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md)
- [📌 REQ-T02-01 A language is added by a pack, never by changing the engine](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [📜 D39 The toolchain of each language pack is chosen in the wizard](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)
- [📜 D3 Language packs](../../specs/06-decisions/product/d3-language-packs.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#tests)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [🎚️ NFR-PLAT-09](../../specs/05-non-functional/platforms.md)
- [📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-08 09:18 | Plan written: 11 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-08 09:32 | Plan fixed: 11 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-08 09:52 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-08 10:47 | Plan set aside: D39 replaces D22, so TICKET.md and PLAN.md are written again (the person's request) | coordinator | ticket-plan started |
| 2026-12-08 11:05 | Plan written: 14 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-08 11:14 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-08 13:27 | No task owned tests/packs/typescript/typescript_pack/conftest.py: given to K05 | test-writer | ➕ added |
| 2026-12-08 13:52 | No task owned tests/ci/workflows/test_ci_workflow.py: given to K12 | implementer | ➕ added |
| 2026-12-08 13:57 | Integrate (Waves): hand-off of K05 refused as a whole, out of its scope: tests/packs/typescript/typescript_pack/conftest.py | ticket_tree.py | ⛔ |
| 2026-12-08 13:57 | Integrate (Waves) | runner | ✅ 5 integrated, 1 blocked, not committed |
| 2026-12-08 13:57 | Wave 1: tests/packs/typescript/typescript_pack/conftest.py blocked K05 and no task owned it: given to K05, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-08 13:57 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-08 13:57 | Wave 1: 6 of 6 tasks done | workers | ✅ |
| 2026-12-08 13:57 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-08 13:57 | Wave 2: 4 of 4 tasks done | workers | ✅ |
| 2026-12-08 13:57 | Wave 3: 1 blocking file(s) sent to their owners: tests/packs/typescript/typescript_pack/test_typescript_pack_contract.py | workers | 🔁 |
| 2026-12-08 13:57 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-08 13:57 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-08 13:57 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-08 13:57 | Verify 1 | verifier | ✅ passed |
| 2026-12-08 13:57 | Review 1 (full) | reviewer | ⚠️ 3 blocking, 8 follow-ups |
| 2026-12-08 13:57 | Review: tests/ci/workflows/test_ci_workflow.py blocked FIX-K12+K14+K13 and no task owned it: given to FIX-K12+K14+K13, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-08 13:57 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-08 13:57 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 3 follow-ups |
| 2026-12-08 13:57 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-08 15:32 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-08 15:32 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| docs/tickets/T2.03/tests-evidences/ | The full flow (install, lint, typecheck, test, build and Playwright for each toolchain) skips locally unless `HSCAFFOLD_NODE_PROJECTS=1` is set, and no evidence file shows a run. K08 says it was verified with pnpm 10, but nothing was saved. Save the output of `HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/packs/typescript/generated_projects -p no:xdist`, or label the pull request `full-matrix` so the three systems run before the merge. |
| src/hscaffold/packs/typescript/toolchains/toolchain.py src/hscaffold/packs/typescript/typescript_pack.py src/hscaffold/packs/typescript/settings/setting_eslint.py | Several things name pnpm whatever toolchain is chosen: `hooks_of`, `steps_of` (CI steps and their pnpm version), the enforcers in `RULES`, the worker `INSTRUCTIONS` and `EslintSettingReader.COMMAND`. An `npm` project would therefore get pnpm hooks and pnpm CI steps. The interface gives these operations no toolchain today, so make them follow the chosen toolchain once T2.05 brings the `{id, toolchain}` entry into the configuration. |
| src/hscaffold/packs/typescript/code_items/__init__.py | `code_items/` is the only source folder of `src/hscaffold/` without an `__init__.py`, so it is imported as a namespace package. Add an empty `__init__.py`, as `settings/`, `skeletons/` and `toolchains/` have. |
| src/hscaffold/packs/typescript/code_items/code_item_scanner.py | In `.tsx`, JSX text that holds an apostrophe (`<p>Don't</p>`) is read as an unterminated string, so a common React file is reported as a gap. In `_declarations`, `before = blanked[: match.start()].rstrip()` copies the whole prefix for every function match, which is quadratic on large files: look back from `match.start()` instead. |
| src/hscaffold/packs/typescript/typescript_pack.py src/hscaffold/packs/typescript/toolchains/toolchain.py src/hscaffold/packs/typescript/skeletons/skeleton.py src/hscaffold/packs/typescript/settings/setting_reader.py src/hscaffold/packs/typescript/code_items/code_item_scanner.py src/hscaffold/packs/language_pack.py | Four classes each declare `PACK_ID = "typescript"`, and the toolchain and the scanner each declare `EXTENSIONS`. There are two different `CONFIG_PATTERNS` lists: the pack's `config_files()` leaves out `prettier.config.*`, `.prettierrc.*` other than json and yaml, and others. `toolchain_skeleton` and `templates_folder` are public on both packs but not declared on `LanguagePack`. Define each once. |
| tests/packs/typescript/toolchains/test_toolchain.py | The `PNPM`, `NPM` and `EXPECTED` tables and the functions `commands()` and `config()` sit at module level. The scanner checks only `src/`, but AGENT.md asks for ClassVars on the test class, or a `helpers.py`. K04 followed that rule in its own file. |
| src/hscaffold/packs/typescript/.graphify/graph.svg src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md | The pack README links `.graphify/graph.svg`. Those two files exist untracked, and they are K13's files in the plan, but `ticket_tree.py diff --ticket T2.03` does not list them. Before the commit, check that `finish` includes them, otherwise the committed README shows a broken graph. |
| src/hscaffold/packs/typescript/templates/vitest/package.json.tpl src/hscaffold/packs/typescript/templates/jest/package.json.tpl | TypeScript 5.9, ESLint 9, Vite 7 and Vitest 3 are pinned below the newest majors because typescript-eslint and ts-jest do not yet accept TypeScript 6 and later (K08). Record a bump once they do. |
| docs/tickets/T2.03/PLAN.md | K12's `done_when`, in both the rendered section and the json block, still asserts `matrix.os == ['ubuntu-latest','macos-latest','windows-latest']`, and its brief still lists the fixed matrix and a single `-n 2` step. After the round-1 fix, that command fails against ci.yml. Change it to assert `needs == 'scope'` and `matrix.os == '${{ fromJSON(needs.scope.outputs.systems) }}'`, or add a note that the review fix replaced it. It does not hold the merge, because a re-run skips K12 once it is integrated. |
| .github/workflows/README.md | Step 3 now has an unwrapped line of about 170 characters ('release and on a `full-matrix` run, ... `uv sync --locked`. On Linux only, it installs the'). The rest of the list wraps at 120, so rewrap this line to match. |
| tests/ci/workflows/test_ci_workflow.py | The new generic check `all(body["needs"] == "scope" ...)` raises KeyError, not a clear assertion failure, if a future job has no `needs`. Use `body.get("needs")`. The `matrices` dict still names its jobs, so a future matrix job is not covered automatically: think about deriving it from every job that has a `strategy`. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T2.03` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-08 09:06:05 |
| 🕒 Last activity | 2026-12-08 15:33:25 |
| ⏱️ **Overall ticket time** (first start to last activity) | **6h27m20s** |
| 🤖 Time with agents working (sum of runs) | 1h24m35s |
| ⏸️ Time between runs (approvals, fixes) | 5h02m45s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **27.91M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 32k · 105k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 254k | 1.73M | 5.34M | **7.33M** |
| 🔵 sonnet | 0k | 231k | 1.21M | 10.51M | **11.96M** |
| 🟣 opus | 0k | 279k | 568k | 7.78M | **8.63M** |
| **All models** | 0k | 766k | 3.51M | 23.63M | **27.91M** |

### 1. ticket-plan · 2026-12-08 09:06:05 to 09:32:18 · ⏱️ 26m12s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 09:06:05 | 09:07:07 | 1m02s | 2 |
| Check | 09:07:08 | 09:07:12 | 0m04s | 1 |
| Plan | 09:07:12 | 09:16:55 | 9m43s | 1 |
| Write | 09:16:55 | 09:32:18 | 15m22s | 5 |

Tokens of this run: 0k · 294k · 754k · 5.82M · **6.87M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T2.03 | 🟢 haiku | 09:06:05 | 09:06:10 | 0m05s | 0k | 0k | 29k | 32k | **62k** |
| ✅ ticket-writer T2.03 | 🔵 sonnet | 09:06:11 | 09:07:07 | 0m56s | 0k | 7k | 71k | 380k | **459k** |
| ✅ check TICKET.md T2.03 | 🟢 haiku | 09:07:08 | 09:07:12 | 0m04s | 0k | 0k | 30k | 32k | **63k** |
| ✅ planner T2.03 | 🟣 opus | 09:07:12 | 09:16:55 | 9m43s | 0k | 76k | 108k | 2.11M | **2.29M** |
| ✅ scribe T2.03 | 🟢 haiku | 09:16:55 | 09:18:24 | 1m28s | 0k | 25k | 129k | 219k | **374k** |
| ✅ check PLAN.md T2.03 | 🟢 haiku | 09:18:27 | 09:18:35 | 0m08s | 0k | 1k | 31k | 32k | **66k** |
| ✅ planner fix T2.03 | 🟣 opus | 09:18:35 | 09:26:47 | 8m11s | 0k | 76k | 113k | 445k | **635k** |
| ✅ scribe fix T2.03 | 🟢 haiku | 09:26:47 | 09:32:06 | 5m19s | 0k | 103k | 208k | 2.54M | **2.85M** |
| ✅ check PLAN.md fix T2.03 | 🟢 haiku | 09:32:07 | 09:32:18 | 0m11s | 0k | 1k | 31k | 32k | **65k** |

### 2. ticket-plan · 2026-12-08 10:47:52 to 11:05:12 · ⏱️ 17m19s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 10:47:52 | 10:48:54 | 1m02s | 2 |
| Check | 10:48:55 | 10:48:59 | 0m04s | 1 |
| Plan | 10:49:00 | 11:01:28 | 12m27s | 1 |
| Write | 11:01:28 | 11:05:12 | 3m43s | 2 |

Tokens of this run: 0k · 180k · 481k · 3.02M · **3.68M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T2.03 | 🟢 haiku | 10:47:52 | 10:47:57 | 0m05s | 0k | 0k | 29k | 32k | **62k** |
| ✅ ticket-writer T2.03 | 🔵 sonnet | 10:47:59 | 10:48:54 | 0m55s | 0k | 7k | 73k | 324k | **405k** |
| ✅ check TICKET.md T2.03 | 🟢 haiku | 10:48:55 | 10:48:59 | 0m04s | 0k | 0k | 30k | 32k | **62k** |
| ✅ planner T2.03 | 🟣 opus | 10:49:00 | 11:01:28 | 12m27s | 0k | 95k | 138k | 2.19M | **2.43M** |
| ✅ scribe T2.03 | 🟢 haiku | 11:01:28 | 11:05:01 | 3m32s | 0k | 74k | 178k | 400k | **653k** |
| ✅ check PLAN.md T2.03 | 🟢 haiku | 11:05:01 | 11:05:12 | 0m10s | 0k | 1k | 31k | 32k | **65k** |

### 3. ticket-run · 2026-12-08 13:22:53 to 13:59:01 · ⏱️ 36m08s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 13:22:53 | 13:23:15 | 0m22s | 4 |
| Waves | 13:23:16 | 13:42:38 | 19m22s | 23 |
| Verify | 13:42:38 | 13:47:12 | 4m34s | 1 |
| Review | 13:47:13 | 13:57:10 | 9m56s | 7 |
| Finish | 13:57:10 | 13:59:01 | 1m50s | 5 |

Tokens of this run: 0k · 284k · 2.00M · 14.48M · **16.77M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T2.03 | 🟢 haiku | 13:22:53 | 13:23:08 | 0m15s | 0k | 1k | 34k | 33k | **70k** |
| ✅ outline 1/3 T2.03 | 🟢 haiku | 13:23:08 | 13:23:14 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 2/3 T2.03 | 🟢 haiku | 13:23:08 | 13:23:15 | 0m06s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 3/3 T2.03 | 🟢 haiku | 13:23:08 | 13:23:14 | 0m05s | 0k | 1k | 32k | 33k | **66k** |
| ✅ K01 test-writer | 🔵 sonnet | 13:23:16 | 13:25:28 | 2m12s | 0k | 8k | 45k | 466k | **520k** |
| ✅ K02 test-writer | 🔵 sonnet | 13:23:16 | 13:25:13 | 1m57s | 0k | 8k | 47k | 463k | **519k** |
| ✅ K03 test-writer | 🔵 sonnet | 13:23:16 | 13:26:01 | 2m45s | 0k | 17k | 56k | 447k | **521k** |
| ✅ K04 test-writer | 🔵 sonnet | 13:23:16 | 13:24:55 | 1m39s | 0k | 7k | 46k | 350k | **403k** |
| ✅ K05 test-writer | 🔵 sonnet | 13:23:16 | 13:27:09 | 3m52s | 0k | 16k | 67k | 562k | **647k** |
| ✅ K06 test-writer | 🔵 sonnet | 13:23:16 | 13:26:12 | 2m56s | 0k | 6k | 47k | 422k | **477k** |
| ✅ integrate Waves | 🟢 haiku | 13:27:09 | 13:27:16 | 0m06s | 0k | 0k | 32k | 33k | **66k** |
| ✅ adopt Wave 1 | 🟢 haiku | 13:27:16 | 13:27:21 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K05 test-writer | 🔵 sonnet | 13:27:22 | 13:29:11 | 1m49s | 0k | 15k | 70k | 645k | **730k** |
| ✅ integrate Waves | 🟢 haiku | 13:29:11 | 13:29:16 | 0m05s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K07 implementer | 🔵 sonnet | 13:29:17 | 13:30:53 | 1m36s | 0k | 9k | 51k | 370k | **432k** |
| ✅ K08 implementer | 🔵 sonnet | 13:29:17 | 13:34:21 | 5m04s | 0k | 22k | 77k | 1.64M | **1.74M** |
| ✅ K09 implementer | 🔵 sonnet | 13:29:17 | 13:34:04 | 4m47s | 0k | 27k | 86k | 1.51M | **1.62M** |
| ✅ K10 implementer | 🔵 sonnet | 13:29:17 | 13:32:25 | 3m07s | 0k | 19k | 60k | 588k | **668k** |
| ✅ integrate Waves | 🟢 haiku | 13:34:21 | 13:34:54 | 0m33s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K11 implementer | 🔵 sonnet | 13:34:55 | 13:37:35 | 2m39s | 0k | 15k | 67k | 727k | **810k** |
| ✅ K12 implementer | 🔵 sonnet | 13:34:55 | 13:35:23 | 0m28s | 0k | 2k | 38k | 163k | **204k** |
| ✅ K05 test-writer (fix) | 🔵 sonnet | 13:37:35 | 13:37:49 | 0m13s | 0k | 0k | 35k | 76k | **113k** |
| ✅ integrate Waves | 🟢 haiku | 13:37:49 | 13:37:54 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K11 implementer | 🔵 sonnet | 13:37:54 | 13:40:10 | 2m15s | 0k | 15k | 66k | 581k | **662k** |
| ✅ integrate Waves | 🟢 haiku | 13:40:28 | 13:41:03 | 0m34s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K13 doc-writer | 🟢 haiku | 13:41:03 | 13:42:01 | 0m58s | 0k | 10k | 64k | 564k | **639k** |
| ✅ K14 doc-writer | 🟢 haiku | 13:41:03 | 13:41:31 | 0m27s | 0k | 4k | 47k | 277k | **329k** |
| ✅ integrate Waves | 🟢 haiku | 13:42:01 | 13:42:38 | 0m36s | 0k | 0k | 32k | 34k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 13:42:38 | 13:47:12 | 4m34s | 0k | 0k | 37k | 71k | **109k** |
| ✅ reviewer round 1 | 🟣 opus | 13:47:13 | 13:51:15 | 4m02s | 0k | 25k | 152k | 2.75M | **2.92M** |
| ❌ FIX-K12+K14+K13 implementer (fix) | 🔵 sonnet | 13:51:16 | 13:52:02 | 0m46s | 0k | 3k | 47k | 231k | **282k** |
| ✅ adopt Review | 🟢 haiku | 13:52:02 | 13:52:07 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ FIX-K12+K14+K13 implementer (fix) | 🔵 sonnet | 13:52:08 | 13:52:49 | 0m41s | 0k | 4k | 43k | 221k | **269k** |
| ✅ integrate Review | 🟢 haiku | 13:52:50 | 13:52:56 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 13:52:56 | 13:56:23 | 3m26s | 0k | 0k | 35k | 73k | **109k** |
| ✅ reviewer round 2 | 🟣 opus | 13:56:24 | 13:57:10 | 0m46s | 0k | 5k | 55k | 283k | **344k** |
| ✅ events T2.03 | 🟢 haiku | 13:57:10 | 13:57:19 | 0m08s | 0k | 2k | 35k | 35k | **73k** |
| ✅ scribe T2.03 | 🟢 haiku | 13:57:19 | 13:57:51 | 0m32s | 0k | 8k | 52k | 144k | **205k** |
| ✅ explainer T2.03 | 🔵 sonnet | 13:57:19 | 13:58:52 | 1m33s | 0k | 13k | 75k | 303k | **392k** |
| ✅ docs check T2.03 1 | 🟢 haiku | 13:58:52 | 13:58:56 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T2.03 | 🟢 haiku | 13:58:57 | 13:59:01 | 0m04s | 0k | 0k | 32k | 34k | **67k** |

### 4. ticket-run · 2026-12-08 15:28:30 to 15:33:25 · ⏱️ 4m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:28:30 | 15:28:53 | 0m23s | 4 |
| Waves | | | not run | 0 |
| Verify | 15:28:54 | 15:32:19 | 3m25s | 1 |
| Review | | | not run | 0 |
| Finish | 15:32:20 | 15:33:25 | 1m05s | 3 |

Tokens of this run: 0k · 7k · 271k · 315k · **594k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T2.03 | 🟢 haiku | 15:28:30 | 15:28:46 | 0m16s | 0k | 2k | 37k | 32k | **72k** |
| ✅ outline 1/3 T2.03 | 🟢 haiku | 15:28:46 | 15:28:52 | 0m05s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T2.03 | 🟢 haiku | 15:28:46 | 15:28:53 | 0m06s | 0k | 1k | 33k | 34k | **69k** |
| ✅ outline 3/3 T2.03 | 🟢 haiku | 15:28:46 | 15:28:52 | 0m05s | 0k | 1k | 32k | 34k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 15:28:54 | 15:32:19 | 3m25s | 0k | 0k | 37k | 71k | **109k** |
| ✅ events T2.03 | 🟢 haiku | 15:32:20 | 15:32:24 | 0m04s | 0k | 0k | 32k | 34k | **66k** |
| ✅ docs check T2.03 1 | 🟢 haiku | 15:32:24 | 15:32:29 | 0m04s | 0k | 0k | 31k | 34k | **66k** |
| ✅ integrator finish T2.03 | 🔵 sonnet | 15:32:29 | 15:33:25 | 0m56s | 0k | 0k | 32k | 39k | **72k** |
<!-- /timings -->
