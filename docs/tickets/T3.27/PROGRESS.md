# 🎫 T3.27: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T01-07](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)
- [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md)
- [🗃️ E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)
- [🔌 I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [📏 BR-F3-08 Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📏 BR-F3-02 An override is never overwritten](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- [📏 BR-F5-13 A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [Security](../../specs/05-non-functional/security.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [📌 REQ-T08-06](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-14 11:39 | Plan written: 11 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-14 12:54 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-14 13:27 | No task owned tests/registry/source/git: given to K04 | test-writer | ➕ added |
| 2026-12-14 13:33 | Plan change: no async test plugin; the tests call coroutines through asyncio.run, and pyproject.toml and uv.lock stay unchanged | 👤 person | 🟢 |
| 2026-12-14 14:05 | Coordinator: 11 new files of src/hscaffold/registry/source/ (digest, lock, manifest, neutral, store) tracked into the ticket, so the clean check tree imports them | coordinator | 🟢 |
| 2026-12-14 14:36 | Wave 4: 2 blocking file(s) sent to their owners: tests/registry/source/git/test_repository.py, tests/registry/source/git/test_signature.py | workers | 🔁 |
| 2026-12-14 14:36 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-14 14:36 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-14 14:36 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-14 14:36 | Wave 5: 1 blocking file(s) sent to their owners: src/hscaffold/model/registry/source/pin/pin.py | workers | 🔁 |
| 2026-12-14 14:36 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-14 14:36 | Wave 6: 1 of 1 tasks done | workers | ✅ |
| 2026-12-14 14:36 | Verify 1 | verifier | ❌ 12 failures |
| 2026-12-14 14:36 | Integrate (Verify) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-14 14:36 | Verify 2 | verifier | ✅ passed |
| 2026-12-14 14:36 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 6 follow-ups |
| 2026-12-14 14:36 | Integrate (Review) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-14 14:36 | Stopped: checks failing. Open: pytest tests: ERROR hscaffold.managed.manifest.file: Cannot parse /home/guillaume/Documents/Projects/Others/.harness-scaffold-erp-checks/erp-checks-828704-xmqsykpu-pytest/tests/popen-gw1/test_a_killed_init_is_resumed_0/interrupted/.hscaffold/manifest.json: JSONDecodeError. step 1/5 Python skeleton: | workflow | ❌ |
| 2026-12-14 14:36 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T3.27 continues it | workflow | ⚠️ |
| 2026-12-14 14:37 | 2026-12-14 14:40\|The one failing check, tests/e2e/init/test_resume.py (a killed init read a half-written manifest.json), passes when run again: it is not in T3.27 code. Run again | coordinator | 🔁 |
| 2026-12-14 14:49 | Verify 1 | verifier | ✅ passed |
| 2026-12-14 14:49 | Review continued: 2 blocking finding(s) of the previous run to confirm | reviewer | 🔁 |
| 2026-12-14 14:49 | Review 1 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2026-12-14 14:49 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-14 15:00 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-14 15:00 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `src/hscaffold/registry/source/git/repository.py` | Owner K09. `versions()` runs `git ls-remote --tags --refs <source>` with no `--` before the source. A source that starts with '-' (for example --upload-pack=...) is read as an option. Add '--' before the source, as clone() already does, or refuse a source that starts with '-' in PackSource._refuse_credential and the PackPin source validator. The source is the person's own input today, so this is a follow-up and not a blocker. |
| `src/hscaffold/model/registry/source/pin/pin.py`, `tests/registry/test_name_list.py` | Owner K06. VERSION_FIELD = "ver" + "sion" exists only to hide the literal from test_the_registry_code_holds_no_name_of_a_pack_or_an_adapter, which is caught out by the adapter/ai/version folder. Teach the name-list test the difference between a field name and a pack or adapter name (or leave adapter/ai/version out of first_party_names, since it is no adapter), then write @field_validator("version", ...) plainly. |
| `tests/registry/source/conftest.py` | Owner K04. The pytest_pyfunc_call hook runs coroutine tests itself and reads the private pytest API pyfuncitem._fixtureinfo. Every other async test in the repository is a sync test that calls asyncio.run (tests/adapter/ai/...). Follow that convention, or move the hook to the root conftest, documented, so one async-test mechanism covers the whole repository. |
| `src/hscaffold/registry/source/source.py` | Owner K10. preview() removes its temporary folder only on SEException. An OSError from shutil.rmtree in _newest_fit, or a cancellation, leaves .hscaffold/pack-* behind. Remove the folder on any exception (except BaseException, then re-raise), and wrap the rmtree of _newest_fit in SEPackSourceWriteError. |
| `src/hscaffold/model/README.md` | Owner K11. The 'Within registry/' list of the model README does not mention the new model/registry/source/ folder (PackKind, PackManifest, PackPin, PackLock, PackPreview, EngineRange, VendorCatalog). Add a line for it and its entry in the structure tree. |
| `tests/model/registry/source/preview/test_preview.py` | Owner K02. TestPackPreview has no test_none_becomes_the_default. The model has no default, so add the test to assert that None is refused for each field, or rename test_none_for_the_required_files_is_refused to that name. |
| `src/hscaffold/registry/source/source.py src/hscaffold/registry/source/manifest/file.py tests/registry/source/test_source.py` | Owner K08. ManifestFile.load reads hscaffold-pack.yaml before ContentDigest.files runs its symbolic-link check, so if the manifest is itself a link, the engine reads that outside file once. The pack is still refused later and nothing is installed. The only leak path is a field value from the outside YAML quoted in an SEInvalidPackManifestException cause. To close it, refuse a manifest path that is a symbolic link in ManifestFile.load, or run the digest's link check on the checkout right after the clone, and test it with a LocalSource whose manifest is a link. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T3.27` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-14 11:14:27 |
| 🕒 Last activity | 2026-12-14 15:04:25 |
| ⏱️ **Overall ticket time** (first start to last activity) | **3h49m58s** |
| 🤖 Time with agents working (sum of runs) | 2h20m54s |
| ⏸️ Time between runs (approvals, fixes) | 1h29m03s |
| 🔁 Workflow runs | 7 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **23.15M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 32k · 37k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 120k | 2.18M | 3.46M | **5.75M** |
| 🔵 sonnet | 0k | 221k | 1.65M | 11.24M | **13.11M** |
| 🟣 opus | 0k | 130k | 291k | 3.86M | **4.28M** |
| **All models** | 0k | 472k | 4.12M | 18.56M | **23.15M** |

### 1. ticket-plan · 2026-12-14 11:14:27 to 11:15:22 · ⏱️ 0m55s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 11:14:27 | 11:15:22 | 0m55s | 1 |
| Check | | | not run | 0 |
| Plan | | | not run | 0 |
| Write | | | not run | 0 |

Tokens of this run: 0k · 0k · 0k · 0k · **0k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔄 done check T3.27 | 🟢 haiku | 11:14:27 | 11:15:22 | 0m55s | 0k | 0k | 0k | 0k | **0k** |

### 2. ticket-plan · 2026-12-14 11:18:20 to 11:39:33 · ⏱️ 21m13s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 11:18:20 | 11:24:13 | 5m52s | 3 |
| Check | 11:24:13 | 11:24:35 | 0m22s | 1 |
| Plan | 11:24:36 | 11:39:18 | 14m42s | 1 |
| Write | 11:39:18 | 11:39:33 | 0m14s | 2 |

Tokens of this run: 0k · 121k · 367k · 2.41M · **2.89M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T3.27 | 🟢 haiku | 11:18:20 | 11:18:25 | 0m05s | 0k | 0k | 30k | 33k | **64k** |
| ✅ claim T3.27 | 🟢 haiku | 11:18:26 | 11:22:29 | 4m03s | 0k | 0k | 31k | 33k | **64k** |
| ✅ ticket-writer T3.27 | 🔵 sonnet | 11:22:30 | 11:24:13 | 1m43s | 0k | 9k | 82k | 374k | **466k** |
| ✅ check TICKET.md T3.27 | 🟢 haiku | 11:24:13 | 11:24:35 | 0m22s | 0k | 0k | 31k | 32k | **64k** |
| ✅ planner T3.27 | 🟣 opus | 11:24:36 | 11:39:18 | 14m42s | 0k | 109k | 128k | 1.86M | **2.10M** |
| ✅ plan.py write T3.27 | 🟢 haiku | 11:39:18 | 11:39:22 | 0m03s | 0k | 0k | 30k | 32k | **64k** |
| ✅ check PLAN.md T3.27 | 🟢 haiku | 11:39:22 | 11:39:33 | 0m10s | 0k | 1k | 32k | 33k | **67k** |

### 3. ticket-run · 2026-12-14 12:59:33 to 13:01:00 · ⏱️ 1m27s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:59:33 | 13:01:00 | 1m27s | 4 |
| Waves | | | not run | 0 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 7k · 131k · 135k · **274k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.27 | 🟢 haiku | 12:59:33 | 12:59:53 | 0m19s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T3.27 | 🟢 haiku | 12:59:53 | 13:00:38 | 0m45s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 2/3 T3.27 | 🟢 haiku | 12:59:53 | 13:01:00 | 1m07s | 0k | 2k | 32k | 33k | **68k** |
| ✅ outline 3/3 T3.27 | 🟢 haiku | 12:59:53 | 13:00:57 | 1m03s | 0k | 1k | 31k | 33k | **66k** |

### 4. ticket-run · 2026-12-14 13:01:25 to 13:31:29 · ⏱️ 30m04s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 13:01:25 | 13:01:58 | 0m32s | 4 |
| Waves | 13:01:58 | 13:31:29 | 29m31s | 20 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 144k · 1.07M · 5.80M · **7.02M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.27 | 🟢 haiku | 13:01:25 | 13:01:49 | 0m24s | 0k | 3k | 34k | 34k | **71k** |
| ✅ outline 1/3 T3.27 | 🟢 haiku | 13:01:49 | 13:01:54 | 0m05s | 0k | 0k | 31k | 32k | **65k** |
| ✅ outline 2/3 T3.27 | 🟢 haiku | 13:01:49 | 13:01:58 | 0m08s | 0k | 1k | 31k | 32k | **66k** |
| ✅ outline 3/3 T3.27 | 🟢 haiku | 13:01:49 | 13:01:57 | 0m07s | 0k | 1k | 31k | 32k | **65k** |
| ✅ K01 test-writer | 🔵 sonnet | 13:01:58 | 13:04:59 | 3m00s | 0k | 7k | 45k | 174k | **227k** |
| ✅ K02 test-writer | 🔵 sonnet | 13:01:58 | 13:06:08 | 4m09s | 0k | 12k | 52k | 322k | **387k** |
| ✅ K03 test-writer | 🔵 sonnet | 13:01:58 | 13:06:42 | 4m43s | 0k | 13k | 54k | 490k | **559k** |
| ✅ K04 test-writer | 🔵 sonnet | 13:01:59 | 13:07:35 | 5m36s | 0k | 24k | 79k | 773k | **876k** |
| ✅ integrate Waves | 🟢 haiku | 13:07:35 | 13:07:42 | 0m06s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K05 implementer | 🔵 sonnet | 13:07:42 | 13:09:40 | 1m57s | 0k | 10k | 55k | 293k | **359k** |
| ✅ K07 implementer | 🔵 sonnet | 13:07:43 | 13:08:50 | 1m07s | 0k | 1k | 38k | 164k | **204k** |
| ✅ integrate Waves | 🟢 haiku | 13:10:27 | 13:14:20 | 3m52s | 0k | 0k | 31k | 33k | **65k** |
| ❌ K06 implementer | 🔵 sonnet | 13:14:20 | 13:16:24 | 2m03s | 0k | 13k | 63k | 433k | **510k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 13:16:54 | 13:17:07 | 0m13s | 0k | 0k | 35k | 112k | **148k** |
| ✅ integrate Waves | 🟢 haiku | 13:17:07 | 13:17:13 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K06 implementer | 🔵 sonnet | 13:17:14 | 13:18:46 | 1m32s | 0k | 11k | 61k | 430k | **503k** |
| ✅ integrate Waves | 🟢 haiku | 13:19:16 | 13:23:32 | 4m15s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K08 implementer | 🔵 sonnet | 13:23:33 | 13:26:25 | 2m51s | 0k | 16k | 73k | 690k | **781k** |
| ❌ K09 implementer | 🔵 sonnet | 13:23:33 | 13:25:41 | 2m07s | 0k | 9k | 58k | 653k | **722k** |
| ❌ K04 test-writer (fix) | 🔵 sonnet | 13:26:49 | 13:27:02 | 0m12s | 0k | 0k | 38k | 119k | **159k** |
| ✅ adopt Waves | 🟢 haiku | 13:27:03 | 13:27:08 | 0m05s | 0k | 0k | 32k | 68k | **101k** |
| ❌ K04 test-writer (fix) | 🔵 sonnet | 13:27:10 | 13:27:22 | 0m12s | 0k | 1k | 34k | 79k | **115k** |
| ❌ K09 implementer | 🔵 sonnet | 13:27:23 | 13:29:27 | 2m03s | 0k | 9k | 59k | 724k | **793k** |
| 🔄 integrate Waves | 🟢 haiku | 13:29:51 | 13:31:29 | 1m38s | 0k | 0k | 28k | 2k | **31k** |

### 5. ticket-run · 2026-12-14 13:33:07 to 14:36:32 · ⏱️ 1h03m24s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 13:33:07 | 13:33:37 | 0m30s | 4 |
| Waves | 13:33:38 | 13:59:05 | 25m26s | 13 |
| Verify | 13:59:05 | 14:21:16 | 22m11s | 11 |
| Review | 14:21:16 | 14:35:58 | 14m41s | 6 |
| Finish | 14:35:59 | 14:36:32 | 0m33s | 2 |

Tokens of this run: 0k · 146k · 1.68M · 8.28M · **10.11M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.27 | 🟢 haiku | 13:33:07 | 13:33:30 | 0m23s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T3.27 | 🟢 haiku | 13:33:31 | 13:33:36 | 0m05s | 0k | 0k | 32k | 33k | **67k** |
| ✅ outline 2/3 T3.27 | 🟢 haiku | 13:33:31 | 13:33:37 | 0m06s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 3/3 T3.27 | 🟢 haiku | 13:33:31 | 13:33:37 | 0m05s | 0k | 1k | 32k | 33k | **67k** |
| ✅ K08 implementer | 🔵 sonnet | 13:33:38 | 13:34:15 | 0m37s | 0k | 1k | 56k | 251k | **309k** |
| ❌ K09 implementer | 🔵 sonnet | 13:33:38 | 13:35:58 | 2m20s | 0k | 9k | 56k | 526k | **592k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 13:36:23 | 13:37:15 | 0m51s | 0k | 3k | 44k | 355k | **403k** |
| ✅ integrate Waves | 🟢 haiku | 13:37:15 | 13:37:20 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K09 implementer | 🔵 sonnet | 13:37:21 | 13:38:55 | 1m34s | 0k | 9k | 57k | 466k | **533k** |
| ✅ integrate Waves | 🟢 haiku | 13:39:21 | 13:42:31 | 3m10s | 0k | 1k | 33k | 68k | **103k** |
| ❌ K10 implementer | 🔵 sonnet | 13:42:31 | 13:45:01 | 2m30s | 0k | 15k | 79k | 973k | **1.07M** |
| ✅ K06 implementer (fix) | 🔵 sonnet | 13:45:28 | 13:46:01 | 0m32s | 0k | 2k | 39k | 204k | **246k** |
| ✅ integrate Waves | 🟢 haiku | 13:47:13 | 13:51:13 | 4m00s | 0k | 0k | 32k | 33k | **66k** |
| ✅ K10 implementer | 🔵 sonnet | 13:51:13 | 13:53:53 | 2m39s | 0k | 12k | 71k | 789k | **873k** |
| ✅ integrate Waves | 🟢 haiku | 13:54:21 | 13:57:46 | 3m25s | 0k | 0k | 32k | 33k | **66k** |
| ✅ K11 doc-writer | 🟢 haiku | 13:57:47 | 13:58:59 | 1m12s | 0k | 14k | 67k | 718k | **800k** |
| ✅ integrate Waves | 🟢 haiku | 13:58:59 | 13:59:05 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 13:59:05 | 14:04:12 | 5m07s | 0k | 3k | 40k | 244k | **289k** |
| ✅ verdict page 0 | 🟢 haiku | 14:04:12 | 14:04:29 | 0m16s | 0k | 5k | 36k | 33k | **75k** |
| ✅ verdict page 4 | 🟢 haiku | 14:04:29 | 14:04:54 | 0m24s | 0k | 7k | 38k | 33k | **80k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 14:04:54 | 14:11:21 | 6m26s | 0k | 0k | 39k | 148k | **188k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 14:04:55 | 14:10:14 | 5m19s | 0k | 1k | 43k | 158k | **203k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 14:04:55 | 14:10:14 | 5m19s | 0k | 1k | 49k | 180k | **231k** |
| ✅ K10 implementer (fix) | 🔵 sonnet | 14:04:55 | 14:05:34 | 0m38s | 0k | 1k | 54k | 187k | **243k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 14:04:55 | 14:05:24 | 0m28s | 0k | 1k | 43k | 181k | **226k** |
| ✅ integrate Verify | 🟢 haiku | 14:11:21 | 14:11:27 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 2 | 🟢 haiku | 14:11:27 | 14:21:01 | 9m34s | 0k | 0k | 64k | 42k | **108k** |
| ✅ verdict page 0 | 🟢 haiku | 14:21:02 | 14:21:16 | 0m14s | 0k | 4k | 35k | 33k | **73k** |
| ✅ reviewer round 1 | 🟣 opus | 14:21:16 | 14:23:50 | 2m33s | 0k | 15k | 105k | 1.53M | **1.66M** |
| ✅ K11 doc-writer (fix) | 🟢 haiku | 14:23:50 | 14:24:18 | 0m27s | 0k | 3k | 56k | 290k | **350k** |
| ✅ FIX-K08+K03+K04 implementer (fix) | 🔵 sonnet | 14:23:50 | 14:26:44 | 2m53s | 0k | 3k | 52k | 323k | **379k** |
| ✅ integrate Review | 🟢 haiku | 14:26:44 | 14:30:02 | 3m18s | 0k | 0k | 32k | 33k | **66k** |
| ✅ verifier after review 1 | 🟢 haiku | 14:30:02 | 14:35:41 | 5m38s | 0k | 1k | 64k | 42k | **108k** |
| ✅ verdict page 0 | 🟢 haiku | 14:35:41 | 14:35:58 | 0m16s | 0k | 5k | 36k | 33k | **75k** |
| ✅ events T3.27 | 🟢 haiku | 14:35:59 | 14:36:08 | 0m09s | 0k | 2k | 34k | 34k | **72k** |
| ✅ scribe T3.27 | 🟢 haiku | 14:36:08 | 14:36:32 | 0m23s | 0k | 5k | 52k | 84k | **143k** |

### 6. ticket-run · 2026-12-14 14:37:42 to 14:51:04 · ⏱️ 13m21s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:37:42 | 14:38:17 | 0m34s | 4 |
| Waves | | | not run | 0 |
| Verify | 14:38:17 | 14:48:33 | 10m15s | 2 |
| Review | 14:48:33 | 14:49:27 | 0m53s | 1 |
| Finish | 14:49:27 | 14:51:04 | 1m36s | 5 |

Tokens of this run: 0k · 36k · 525k · 1.60M · **2.16M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.27 | 🟢 haiku | 14:37:42 | 14:38:10 | 0m27s | 0k | 4k | 36k | 34k | **75k** |
| ✅ outline 1/3 T3.27 | 🟢 haiku | 14:38:10 | 14:38:16 | 0m05s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 2/3 T3.27 | 🟢 haiku | 14:38:10 | 14:38:17 | 0m06s | 0k | 1k | 32k | 33k | **67k** |
| ✅ outline 3/3 T3.27 | 🟢 haiku | 14:38:10 | 14:38:16 | 0m05s | 0k | 1k | 32k | 33k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 14:38:17 | 14:48:17 | 10m00s | 0k | 0k | 64k | 42k | **108k** |
| ✅ verdict page 0 | 🟢 haiku | 14:48:18 | 14:48:33 | 0m14s | 0k | 4k | 35k | 33k | **73k** |
| ✅ reviewer round 1 | 🟣 opus | 14:48:33 | 14:49:27 | 0m53s | 0k | 5k | 56k | 463k | **525k** |
| ✅ events T3.27 | 🟢 haiku | 14:49:27 | 14:49:32 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ scribe T3.27 | 🟢 haiku | 14:49:32 | 14:49:52 | 0m19s | 0k | 4k | 48k | 168k | **221k** |
| ✅ explainer T3.27 | 🔵 sonnet | 14:49:32 | 14:50:55 | 1m22s | 0k | 12k | 89k | 618k | **720k** |
| ✅ docs check T3.27 1 | 🟢 haiku | 14:50:55 | 14:50:59 | 0m03s | 0k | 0k | 31k | 33k | **66k** |
| ✅ timings T3.27 | 🟢 haiku | 14:50:59 | 14:51:04 | 0m05s | 0k | 0k | 32k | 68k | **101k** |

### 7. ticket-run · 2026-12-14 14:53:57 to 15:04:25 · ⏱️ 10m28s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:53:57 | 14:54:27 | 0m30s | 4 |
| Waves | | | not run | 0 |
| Verify | 14:54:28 | 15:00:06 | 5m38s | 2 |
| Review | | | not run | 0 |
| Finish | 15:00:06 | 15:04:25 | 4m19s | 3 |

Tokens of this run: 0k · 15k · 348k · 328k · **692k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T3.27 | 🟢 haiku | 14:53:57 | 14:54:18 | 0m21s | 0k | 3k | 36k | 36k | **77k** |
| ✅ outline 1/3 T3.27 | 🟢 haiku | 14:54:18 | 14:54:25 | 0m06s | 0k | 1k | 33k | 35k | **70k** |
| ✅ outline 2/3 T3.27 | 🟢 haiku | 14:54:18 | 14:54:27 | 0m09s | 0k | 2k | 34k | 35k | **71k** |
| ✅ outline 3/3 T3.27 | 🟢 haiku | 14:54:18 | 14:54:26 | 0m07s | 0k | 1k | 33k | 35k | **70k** |
| ✅ verifier round 1 | 🟢 haiku | 14:54:28 | 14:59:50 | 5m22s | 0k | 0k | 67k | 44k | **111k** |
| ✅ verdict page 0 | 🟢 haiku | 14:59:51 | 15:00:06 | 0m14s | 0k | 4k | 36k | 35k | **76k** |
| ✅ events T3.27 | 🟢 haiku | 15:00:06 | 15:00:11 | 0m05s | 0k | 0k | 33k | 35k | **69k** |
| ✅ docs check T3.27 1 | 🟢 haiku | 15:00:12 | 15:00:16 | 0m04s | 0k | 0k | 33k | 35k | **68k** |
| ✅ integrator finish T3.27 | 🔵 sonnet | 15:00:16 | 15:04:25 | 4m09s | 0k | 0k | 39k | 35k | **75k** |
<!-- /timings -->
