# 🎫 T9.07: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)
- [📜 D17](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📝 UC-F6-06 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)
- [🔀 FL-F6-02 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md)
- [📏 BR-F6-03 A release reaches the main branch by itself](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [Layout](../../technical/layout.md)
- [🔐 Security](../../specs/05-non-functional/security.md)
- [Licences of dependencies](../../specs/05-non-functional/licences-of-dependencies.md)
<!-- /ticket:specs -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| .github/workflows/release.yml tests/packaging/release/workflow/test_verify.py | In the verify job, the Serve step starts the local server on Windows with a Git Bash `nohup ... &`. package-winget-scoop.yml uses `Start-Process` in pwsh for the same thing on Windows. Nothing proves the bash form keeps the server alive into the next step on a Windows runner. Either start the server with Start-Process on Windows, as the winget workflow does, or confirm it works in the first dry run on a test tag. Update test_verify.py's Serve assertions to match. Owning task: K13 (tests K05). |
| packaging/release/push.sh | The base64 Basic credential built from TOKEN is a value GitHub does not mask, unlike the raw secret. Nothing prints it today, but actions/checkout does the same and registers it with `echo "::add-mask::$credential"`. Do that too, before the first git call, and add a test in tests/packaging/release/test_push.py that the output never holds the base64 value. Owning task: K11 (tests K04). |
| docs/tickets/T9.07/PROGRESS.md | The proof in this ticket is structural: the YAML tests, plus child-process tests of plan.py, assets.py, summary.py and push.sh. The dry run on a test tag that REQ-T10-07 names can only run once release.yml is on the remote. Record it as the first thing to do after the merge: push a test tag such as v0.0.0-rc1 and check the artefact list, that no publish-* job ran, and the summary. Owning task: K13. |
| packaging/release/plan.py tests/packaging/release/test_plan.py | ReleasePlan has a staticmethod `project_version(pyproject)`, and `__init__` stores a string attribute under the same name, which shadows the method on the instance. It works because main calls the method on the class, but it reads badly. Rename the static method to `read_project_version`, or rename the attribute. Owning task: K08 (tests K01). |
| packaging/release/summary.py tests/packaging/release/test_summary.py | The winget row prints `winget install --id Gpbcom.HarnessScaffold` whenever HSCAFFOLD_WINGET_REPOSITORY is set. push.sh only pushes to that repository and never opens the pull request to microsoft/winget-pkgs (a recorded assumption), so that command does not work until winget-pkgs accepts the manifest. Say so in the summary row: give the destination repository, or mark it pending the winget-pkgs pull request. Owning task: K10 (tests K03). |
| .github/workflows/release.yml docs/harness/rules/tkt-26.md | The new release.yml is the distribution pipeline and takes only a `dry-run` input. The dormant TKT-26 `/release` skill expects a release.yml started on develop with `-f version`. The maintainer should settle the clash, for example by renaming one of the two, before TKT-26 is woken. Owning task: none in this plan, maintainer decision. |

## 📆 Events

| Time | Event | By | Result |
|---|---|---|---|
| 2026-12-23 15:30 | Plan written: 15 tasks, 3 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-23 16:39 | Integrate (Waves) | runner | ✅ 7 integrated, 0 blocked, not committed |
| 2026-12-23 16:39 | Wave 1: 7 of 7 tasks done | workers | ✅ |
| 2026-12-23 16:39 | Integrate (Waves) | runner | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-23 16:39 | Wave 2: 6 of 6 tasks done | workers | ✅ |
| 2026-12-23 16:39 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-23 16:39 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2026-12-23 16:39 | Verify 1 | verifier | ❌ 1 failures |
| 2026-12-23 16:39 | Integrate (Verify) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 16:39 | Verify 2 | verifier | ❌ 1 failures |
| 2026-12-23 16:39 | Verify: docs/tickets/HARNESS-EFFICIENCY-P8.md blocks FIX-tests/harness/efficiency/test_efficiency_reports.py and no task of the plan owns it, plan change needed | workflow | ⛔ |
| 2026-12-23 16:39 | Stopped: a fixer blocked, or a hand-off refused as a whole, by a file no task of the approved plan owns, or by a file whose adoption left PLAN.md failing check_plan.py, plan change needed (TKT-19). Open: pytest harness tests/harness/efficiency/test_efficiency_reports.py: FAILED tests/harness/efficiency/test_efficiency_reports.py::TestEfficiencyReports::test_every_report_of_the_repository_is_valid_and_every_done_phase_has_one - AssertionError: docs/tickets/HARNESS-EFFICIENCY-P8.md is missing: run the | workflow | ❌ |
| 2026-12-23 16:39 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T9.07 continues it | workflow | ⚠️ |
| 2026-12-23 17:49 | Verify 1 | verifier | ✅ passed |
| 2026-12-23 17:49 | Review 1 (full) | reviewer | ✅ 0 blocking, 6 follow-ups |
| 2026-12-23 17:49 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-23 18:37 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-23 18:37 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.07` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-23 15:15:54 |
| 🕒 Last activity | 2026-12-23 18:40:42 |
| ⏱️ **Overall ticket time** (first start to last activity) | **3h24m47s** |
| 🤖 Time with agents working (sum of runs) | 2h54m49s |
| ⏸️ Time between runs (approvals, fixes) | 29m58s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **14.22M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 32k · 39k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 72k | 1.53M | 2.45M | **4.05M** |
| 🔵 sonnet | 0k | 141k | 1.07M | 4.45M | **5.66M** |
| 🟣 opus | 0k | 120k | 260k | 4.13M | **4.51M** |
| **All models** | 0k | 333k | 2.86M | 11.02M | **14.22M** |

### 1. ticket-plan · 2026-12-23 15:15:54 to 15:31:24 · ⏱️ 15m29s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 15:15:54 | 15:17:04 | 1m10s | 3 |
| Check | 15:17:04 | 15:17:11 | 0m06s | 1 |
| Plan | 15:17:12 | 15:30:47 | 13m35s | 1 |
| Write | 15:30:47 | 15:31:24 | 0m36s | 2 |

Tokens of this run: 0k · 111k · 392k · 2.36M · **2.86M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.07 | 🟢 haiku | 15:15:54 | 15:16:01 | 0m07s | 0k | 0k | 33k | 35k | **68k** |
| ✅ claim T9.07 | 🟢 haiku | 15:16:03 | 15:16:10 | 0m07s | 0k | 0k | 33k | 35k | **68k** |
| ✅ ticket-writer T9.07 | 🔵 sonnet | 15:16:12 | 15:17:04 | 0m52s | 0k | 9k | 73k | 282k | **365k** |
| ✅ check TICKET.md T9.07 | 🟢 haiku | 15:17:04 | 15:17:11 | 0m06s | 0k | 0k | 33k | 35k | **69k** |
| ✅ planner T9.07 | 🟣 opus | 15:17:12 | 15:30:47 | 13m35s | 0k | 99k | 152k | 1.90M | **2.15M** |
| ✅ plan.py write T9.07 | 🟢 haiku | 15:30:47 | 15:30:51 | 0m03s | 0k | 0k | 32k | 35k | **68k** |
| ✅ check PLAN.md T9.07 | 🟢 haiku | 15:30:52 | 15:31:24 | 0m32s | 0k | 1k | 34k | 35k | **71k** |

### 2. ticket-run · 2026-12-23 15:36:04 to 16:40:00 · ⏱️ 1h03m56s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:36:04 | 15:37:08 | 1m04s | 4 |
| Waves | 15:37:09 | 15:48:10 | 11m01s | 18 |
| Verify | 15:48:11 | 16:39:50 | 51m39s | 8 |
| Review | | | not run | 0 |
| Finish | 16:39:51 | 16:40:00 | 0m09s | 1 |

Tokens of this run: 0k · 154k · 1.49M · 5.13M · **6.78M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.07 | 🟢 haiku | 15:36:04 | 15:36:39 | 0m34s | 0k | 3k | 35k | 34k | **73k** |
| ✅ outline 1/3 T9.07 | 🟢 haiku | 15:36:39 | 15:36:44 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ outline 2/3 T9.07 | 🟢 haiku | 15:36:39 | 15:37:08 | 0m29s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 3/3 T9.07 | 🟢 haiku | 15:36:39 | 15:36:44 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K01 test-writer | 🔵 sonnet | 15:37:09 | 15:41:59 | 4m49s | 0k | 9k | 52k | 291k | **353k** |
| ✅ K02 test-writer | 🔵 sonnet | 15:37:10 | 15:41:33 | 4m22s | 0k | 6k | 48k | 180k | **236k** |
| ✅ K03 test-writer | 🔵 sonnet | 15:37:11 | 15:42:02 | 4m51s | 0k | 12k | 55k | 247k | **316k** |
| ✅ K04 test-writer | 🔵 sonnet | 15:37:11 | 15:40:17 | 3m05s | 0k | 9k | 46k | 214k | **270k** |
| ✅ K05 test-writer | 🔵 sonnet | 15:37:12 | 15:41:16 | 4m03s | 0k | 12k | 60k | 251k | **324k** |
| ✅ K06 test-writer | 🔵 sonnet | 15:37:13 | 15:40:45 | 3m31s | 0k | 14k | 66k | 254k | **335k** |
| ✅ K07 test-writer | 🔵 sonnet | 15:37:13 | 15:38:23 | 1m09s | 0k | 5k | 67k | 333k | **405k** |
| ✅ integrate Waves | 🟢 haiku | 15:42:06 | 15:42:49 | 0m42s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K08 implementer | 🔵 sonnet | 15:42:50 | 15:45:29 | 2m39s | 0k | 7k | 55k | 343k | **406k** |
| ✅ K09 implementer | 🔵 sonnet | 15:42:51 | 15:45:59 | 3m08s | 0k | 4k | 47k | 127k | **179k** |
| ✅ K10 implementer | 🔵 sonnet | 15:42:51 | 15:45:44 | 2m52s | 0k | 7k | 52k | 187k | **247k** |
| ✅ K11 implementer | 🔵 sonnet | 15:42:52 | 15:44:33 | 1m40s | 0k | 4k | 41k | 169k | **215k** |
| ✅ K12 implementer | 🔵 sonnet | 15:42:53 | 15:46:36 | 3m43s | 0k | 2k | 44k | 173k | **220k** |
| ✅ K13 implementer | 🔵 sonnet | 15:42:54 | 15:46:16 | 3m22s | 0k | 14k | 94k | 511k | **621k** |
| ✅ integrate Waves | 🟢 haiku | 15:46:39 | 15:46:53 | 0m13s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K14 doc-writer | 🟢 haiku | 15:46:54 | 15:48:03 | 1m08s | 0k | 13k | 80k | 579k | **673k** |
| ✅ K15 doc-writer | 🟢 haiku | 15:46:55 | 15:47:51 | 0m56s | 0k | 9k | 71k | 582k | **663k** |
| ✅ integrate Waves | 🟢 haiku | 15:48:03 | 15:48:10 | 0m06s | 0k | 0k | 32k | 34k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 15:48:11 | 16:11:25 | 23m14s | 0k | 0k | 60k | 9k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 16:11:25 | 16:11:35 | 0m10s | 0k | 2k | 33k | 34k | **70k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 16:11:36 | 16:12:56 | 1m19s | 0k | 1k | 42k | 123k | **167k** |
| ✅ integrate Verify | 🟢 haiku | 16:12:56 | 16:13:02 | 0m05s | 0k | 0k | 32k | 34k | **66k** |
| ✅ verifier round 2 | 🟢 haiku | 16:13:03 | 16:39:12 | 26m08s | 0k | 0k | 66k | 4k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 16:39:12 | 16:39:23 | 0m11s | 0k | 3k | 34k | 34k | **71k** |
| ❌ FIX-tests/harness/efficiency/test_efficiency_reports.py test-writer (fix) | 🔵 sonnet | 16:39:24 | 16:39:45 | 0m21s | 0k | 2k | 44k | 134k | **181k** |
| ✅ adopt Verify | 🟢 haiku | 16:39:46 | 16:39:50 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ events T9.07 | 🟢 haiku | 16:39:51 | 16:40:00 | 0m09s | 0k | 2k | 34k | 35k | **72k** |

### 3. ticket-run · 2026-12-23 16:59:00 to 17:51:42 · ⏱️ 52m41s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 16:59:00 | 17:05:45 | 6m44s | 4 |
| Waves | | | not run | 0 |
| Verify | 17:05:45 | 17:45:57 | 40m11s | 2 |
| Review | 17:45:57 | 17:49:43 | 3m45s | 1 |
| Finish | 17:49:43 | 17:51:42 | 1m59s | 5 |

Tokens of this run: 0k · 56k · 637k · 3.24M · **3.93M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.07 | 🟢 haiku | 16:59:00 | 17:05:26 | 6m25s | 0k | 3k | 67k | 3k | **73k** |
| ✅ outline 1/3 T9.07 | 🟢 haiku | 17:05:27 | 17:05:32 | 0m05s | 0k | 0k | 31k | 34k | **66k** |
| ✅ outline 2/3 T9.07 | 🟢 haiku | 17:05:27 | 17:05:39 | 0m12s | 0k | 0k | 31k | 34k | **66k** |
| ✅ outline 3/3 T9.07 | 🟢 haiku | 17:05:27 | 17:05:45 | 0m18s | 0k | 0k | 31k | 34k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 17:05:45 | 17:45:48 | 40m02s | 0k | 0k | 63k | 9k | **73k** |
| ✅ verdict page 0 | 🟢 haiku | 17:45:49 | 17:45:57 | 0m08s | 0k | 2k | 32k | 34k | **68k** |
| ✅ reviewer round 1 | 🟣 opus | 17:45:57 | 17:49:43 | 3m45s | 0k | 20k | 108k | 2.23M | **2.36M** |
| ✅ events T9.07 | 🟢 haiku | 17:49:43 | 17:49:47 | 0m04s | 0k | 0k | 31k | 34k | **66k** |
| ✅ scribe T9.07 | 🟢 haiku | 17:49:47 | 17:50:14 | 0m26s | 0k | 6k | 48k | 167k | **222k** |
| ✅ explainer T9.07 | 🔵 sonnet | 17:49:47 | 17:51:34 | 1m46s | 0k | 18k | 131k | 584k | **735k** |
| ✅ docs check T9.07 1 | 🟢 haiku | 17:51:34 | 17:51:38 | 0m03s | 0k | 0k | 30k | 34k | **65k** |
| ✅ timings T9.07 | 🟢 haiku | 17:51:38 | 17:51:42 | 0m03s | 0k | 0k | 30k | 34k | **65k** |

### 4. ticket-run · 2026-12-23 17:58:00 to 18:40:42 · ⏱️ 42m41s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 17:58:00 | 17:58:32 | 0m31s | 4 |
| Waves | | | not run | 0 |
| Verify | 17:58:32 | 18:36:48 | 38m15s | 2 |
| Review | | | not run | 0 |
| Finish | 18:36:48 | 18:40:42 | 3m53s | 3 |

Tokens of this run: 0k · 10k · 334k · 296k · **641k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.07 | 🟢 haiku | 17:58:00 | 17:58:26 | 0m26s | 0k | 3k | 35k | 36k | **75k** |
| ✅ outline 1/3 T9.07 | 🟢 haiku | 17:58:27 | 17:58:32 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| ✅ outline 2/3 T9.07 | 🟢 haiku | 17:58:27 | 17:58:31 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| ✅ outline 3/3 T9.07 | 🟢 haiku | 17:58:27 | 17:58:32 | 0m05s | 0k | 1k | 32k | 35k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 17:58:32 | 18:36:38 | 38m06s | 0k | 0k | 64k | 9k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 18:36:39 | 18:36:48 | 0m08s | 0k | 2k | 33k | 35k | **70k** |
| ✅ events T9.07 | 🟢 haiku | 18:36:48 | 18:37:23 | 0m35s | 0k | 0k | 31k | 35k | **68k** |
| ✅ docs check T9.07 1 | 🟢 haiku | 18:37:25 | 18:40:36 | 3m11s | 0k | 0k | 31k | 35k | **67k** |
| 🔄 integrator finish T9.07 | 🔵 sonnet | 18:40:37 | 18:40:42 | 0m05s | 0k | 0k | 40k | 36k | **78k** |
<!-- /timings -->
