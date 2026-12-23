# 🎫 T9.06: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [🔐 Security](../../specs/05-non-functional/security.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-22 12:29 | Plan written: 7 tasks, 3 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-22 12:58 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-22 13:56 | Integrate (Waves) | runner | ✅ 3 integrated, 0 blocked, not committed |
| 2026-12-22 13:56 | Wave 1: 3 of 3 tasks done | workers | ✅ |
| 2026-12-22 13:56 | Wave 2: 3 of 3 tasks done | workers | ✅ |
| 2026-12-22 13:56 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-22 13:56 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-22 13:56 | Verify 1 | verifier | ✅ passed |
| 2026-12-22 13:56 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 4 follow-ups |
| 2026-12-22 13:56 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-22 13:56 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 2 follow-ups |
| 2026-12-22 13:56 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-22 14:45 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-22 14:45 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| `.github/workflows/README.md` | In the 'How it works' paragraph, the edited sentence says only the merge job of `automerge.yml` and the checksums job of `package-checksums.yml` raise permissions above `contents: read`. The test-index and pypi jobs of `package-pypi.yml` also raise `id-token: write`. The original sentence was already wrong, but this ticket rewrote it. List every job that raises a permission. Also move sections `### 13` and `### 14` after `### 12. package-pypi.yml, job pypi`: they now sit between two sections both numbered 9. |
| `.github/workflows/package-checksums.yml`, `.github/workflows/README.md`, `tests/packaging/checksum/test_workflow.py` | Both downloads use the same run-id. The `hscaffold-*` archives come from `package-binaries.yml` and `pypi-dist` comes from `package-pypi.yml`, two separate workflows, so a run started by hand cannot gather a complete release until T9.07's pipeline calls both in one run. The README line 'the job runs by hand until then' overstates this. Either accept two inputs (`binaries-run-id` and `pypi-run-id`) or say in the README that a run by hand needs one run that holds both artefact sets. |
| `packaging/checksums/scan.py`, `tests/packaging/checksum/scan/test_scan.py`, `tests/packaging/checksum/scan/conftest.py` | The scan opens one level of `.zip`, `.whl` and `.tar.gz` members but never a nested archive, such as cx_Freeze's `lib/library.zip` inside the frozen `tar.gz`, whose members are compressed. Scan nested zip members recursively, with a depth limit, and add a planted-in-nested-zip case. Separately, `PATTERNS` copies the secret rules of `src/hscaffold/conf/app.yaml` by hand, so the two lists can drift. Add a test that checks that every secret rule of `app.yaml` has a matching pattern in `scan.py`. |
| `packaging/checksums/verify.ps1`, `tests/packaging/checksum/verify/test_powershell.py` | A `SHA256SUMS` line with no name calls `TrimStart` on `$null`. That raises an error instead of printing a clean FAILED line. Check that `$parts.Count -ge 2` and report the line as FAILED, and add a malformed-line test. These tests only run where `pwsh` exists (CI's `windows-latest`), so the script has not been run locally. |
| `packaging/README.md` | In the Mermaid diagram of 'The checksums' (line 212), the node still reads 'attest-build-provenance signs SHA256SUMS'. Relabel it to say it attests each artefact listed in `SHA256SUMS`, so it matches step 4 and the workflow's `subject-checksums`. |
| `packaging/README.md` | The reworded 'No credential ships' bullet (line 100) and step 4 (line 231) run past 120 characters. Rewrap them to fit the README's line width. The bullet could also say 'GitHub, GitLab or PyPI token, an AWS key or an API key', as step 3 does, because the first three are tokens, not keys. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.06` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-22 12:18:13 |
| 🕒 Last activity | 2026-12-22 14:45:24 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h27m10s** |
| 🤖 Time with agents working (sum of runs) | 1h38m53s |
| ⏸️ Time between runs (approvals, fixes) | 48m17s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **8.51M** |
| 📦 Context of a step's first call (smallest · median · largest) | 32k · 33k · 39k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 52k | 1.27M | 2.01M | **3.33M** |
| 🔵 sonnet | 0k | 52k | 455k | 2.07M | **2.58M** |
| 🟣 opus | 0k | 66k | 248k | 2.28M | **2.60M** |
| **All models** | 0k | 170k | 1.97M | 6.36M | **8.51M** |

### 1. ticket-plan · 2026-12-22 12:18:13 to 12:29:40 · ⏱️ 11m26s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 12:18:13 | 12:21:34 | 3m20s | 3 |
| Check | 12:21:34 | 12:22:26 | 0m51s | 1 |
| Plan | 12:22:26 | 12:29:24 | 6m57s | 1 |
| Write | 12:29:24 | 12:29:40 | 0m16s | 2 |

Tokens of this run: 0k · 54k · 328k · 1.11M · **1.49M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.06 | 🟢 haiku | 12:18:13 | 12:19:20 | 1m06s | 0k | 0k | 33k | 35k | **69k** |
| ✅ claim T9.06 | 🟢 haiku | 12:19:20 | 12:20:21 | 1m00s | 0k | 0k | 33k | 35k | **69k** |
| ✅ ticket-writer T9.06 | 🔵 sonnet | 12:20:21 | 12:21:34 | 1m13s | 0k | 5k | 62k | 314k | **382k** |
| ✅ check TICKET.md T9.06 | 🟢 haiku | 12:21:34 | 12:22:26 | 0m51s | 0k | 0k | 33k | 35k | **69k** |
| ✅ planner T9.06 | 🟣 opus | 12:22:26 | 12:29:24 | 6m57s | 0k | 45k | 98k | 617k | **762k** |
| ✅ plan.py write T9.06 | 🟢 haiku | 12:29:24 | 12:29:28 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| ✅ check PLAN.md T9.06 | 🟢 haiku | 12:29:28 | 12:29:40 | 0m12s | 0k | 1k | 34k | 35k | **71k** |

### 2. ticket-run · 2026-12-22 12:59:20 to 13:58:25 · ⏱️ 59m05s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:59:20 | 13:06:05 | 6m45s | 4 |
| Waves | 13:06:06 | 13:19:30 | 13m23s | 10 |
| Verify | 13:19:30 | 13:34:23 | 14m53s | 2 |
| Review | 13:34:24 | 13:55:55 | 21m31s | 6 |
| Finish | 13:55:55 | 13:58:25 | 2m29s | 6 |

Tokens of this run: 0k · 107k · 1.30M · 5.00M · **6.41M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.06 | 🟢 haiku | 12:59:20 | 13:00:01 | 0m41s | 0k | 3k | 37k | 37k | **78k** |
| ✅ outline 1/3 T9.06 | 🟢 haiku | 13:00:01 | 13:06:01 | 5m59s | 0k | 0k | 33k | 36k | **70k** |
| ✅ outline 2/3 T9.06 | 🟢 haiku | 13:00:01 | 13:04:09 | 4m07s | 0k | 0k | 33k | 36k | **70k** |
| ✅ outline 3/3 T9.06 | 🟢 haiku | 13:00:01 | 13:06:05 | 6m03s | 0k | 0k | 33k | 36k | **70k** |
| ✅ K01 test-writer | 🔵 sonnet | 13:06:06 | 13:12:58 | 6m51s | 0k | 10k | 51k | 457k | **519k** |
| ✅ K02 test-writer | 🔵 sonnet | 13:06:07 | 13:12:41 | 6m33s | 0k | 7k | 46k | 274k | **328k** |
| ✅ K03 test-writer | 🔵 sonnet | 13:06:08 | 13:09:45 | 3m37s | 0k | 5k | 45k | 181k | **233k** |
| ✅ integrate Waves | 🟢 haiku | 13:12:58 | 13:13:35 | 0m36s | 0k | 0k | 33k | 35k | **69k** |
| ✅ K04 implementer | 🔵 sonnet | 13:13:35 | 13:14:12 | 0m36s | 0k | 4k | 44k | 178k | **227k** |
| ✅ K05 implementer | 🔵 sonnet | 13:13:36 | 13:14:14 | 0m38s | 0k | 4k | 41k | 171k | **216k** |
| ✅ K06 implementer | 🔵 sonnet | 13:13:37 | 13:17:20 | 3m43s | 0k | 2k | 40k | 171k | **214k** |
| ✅ integrate Waves | 🟢 haiku | 13:17:20 | 13:17:59 | 0m39s | 0k | 0k | 33k | 36k | **70k** |
| ✅ K07 doc-writer | 🟢 haiku | 13:18:00 | 13:19:23 | 1m23s | 0k | 18k | 88k | 741k | **849k** |
| ✅ integrate Waves | 🟢 haiku | 13:19:23 | 13:19:30 | 0m06s | 0k | 0k | 33k | 36k | **70k** |
| ✅ verifier round 1 | 🟢 haiku | 13:19:30 | 13:34:11 | 14m41s | 0k | 0k | 72k | 39k | **112k** |
| ✅ verdict page 0 | 🟢 haiku | 13:34:11 | 13:34:23 | 0m12s | 0k | 3k | 36k | 73k | **113k** |
| ✅ reviewer round 1 | 🟣 opus | 13:34:24 | 13:37:17 | 2m52s | 0k | 17k | 104k | 1.51M | **1.63M** |
| ✅ K07 doc-writer (fix) | 🟢 haiku | 13:37:18 | 13:37:30 | 0m12s | 0k | 1k | 44k | 120k | **166k** |
| ✅ integrate Review | 🟢 haiku | 13:37:31 | 13:37:37 | 0m06s | 0k | 0k | 33k | 35k | **70k** |
| ✅ verifier after review 1 | 🟢 haiku | 13:37:37 | 13:55:21 | 17m43s | 0k | 0k | 64k | 9k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 13:55:21 | 13:55:29 | 0m07s | 0k | 1k | 34k | 35k | **71k** |
| ✅ reviewer round 2 | 🟣 opus | 13:55:29 | 13:55:55 | 0m26s | 0k | 2k | 45k | 161k | **209k** |
| ✅ events T9.06 | 🟢 haiku | 13:55:55 | 13:56:38 | 0m42s | 0k | 1k | 34k | 36k | **72k** |
| ✅ scribe T9.06 | 🟢 haiku | 13:56:38 | 13:58:12 | 1m33s | 0k | 4k | 48k | 125k | **178k** |
| ✅ explainer T9.06 | 🔵 sonnet | 13:56:38 | 13:57:54 | 1m15s | 0k | 10k | 86k | 318k | **416k** |
| ✅ docs check T9.06 1 | 🟢 haiku | 13:58:12 | 13:58:16 | 0m04s | 0k | 0k | 33k | 35k | **69k** |
| ✅ timings T9.06 | 🟢 haiku | 13:58:16 | 13:58:21 | 0m04s | 0k | 0k | 33k | 35k | **69k** |
| ✅ timings T9.06 | 🟢 haiku | 13:58:21 | 13:58:25 | 0m04s | 0k | 0k | 33k | 35k | **69k** |

### 3. ticket-run · 2026-12-22 14:17:03 to 14:45:24 · ⏱️ 28m21s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:17:03 | 14:18:19 | 1m16s | 4 |
| Waves | | | not run | 0 |
| Verify | 14:18:19 | 14:45:11 | 26m51s | 2 |
| Review | | | not run | 0 |
| Finish | 14:45:11 | 14:45:24 | 0m13s | 3 |

Tokens of this run: 0k · 8k · 340k · 252k · **602k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.06 | 🟢 haiku | 14:17:03 | 14:17:29 | 0m25s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T9.06 | 🟢 haiku | 14:17:29 | 14:18:17 | 0m48s | 0k | 0k | 32k | 35k | **68k** |
| ✅ outline 2/3 T9.06 | 🟢 haiku | 14:17:29 | 14:18:09 | 0m40s | 0k | 0k | 32k | 35k | **68k** |
| ✅ outline 3/3 T9.06 | 🟢 haiku | 14:17:29 | 14:18:19 | 0m50s | 0k | 0k | 32k | 35k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 14:18:19 | 14:45:03 | 26m43s | 0k | 0k | 69k | 4k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 14:45:03 | 14:45:11 | 0m07s | 0k | 1k | 34k | 35k | **71k** |
| ✅ events T9.06 | 🟢 haiku | 14:45:11 | 14:45:18 | 0m07s | 0k | 0k | 33k | 35k | **69k** |
| ✅ docs check T9.06 1 | 🟢 haiku | 14:45:18 | 14:45:22 | 0m04s | 0k | 0k | 32k | 35k | **68k** |
| 🔄 integrator finish T9.06 | 🔵 sonnet | 14:45:22 | 14:45:24 | 0m02s | 0k | 0k | 35k | 0k | **36k** |
<!-- /timings -->
