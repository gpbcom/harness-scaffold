# T6.04: Publish a branch with its automerge pull request

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)
- [BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)
- [I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations)
- [REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)
- [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📌 REQ-T03-01 One interface for every Git host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)
- [📌 REQ-T03-02 GitHub](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)
- [📌 REQ-T03-03 GitLab](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)
- [📌 REQ-T03-04 Bitbucket](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md)
- [📜 D5 Git hosts of the first release](../../specs/06-decisions/product/d5-git-hosts-of-the-first-release.md)
- [🏗️ Git host interface](../../technical/interfaces/git-host.md#long-lived-branches)
- [🏗️ GitHub adapter](../../technical/adapters/github.md#automerge)
- [🏗️ GitLab adapter](../../technical/adapters/gitlab.md)
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure)
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📝 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-23 10:17 | Plan written: 10 tasks, 6 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-23 10:19 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-23 12:20 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2026-12-23 12:20 | Wave 1: 4 of 4 tasks done | workers | ✅ |
| 2026-12-23 12:20 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 12:20 | Wave 2: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 12:20 | Wave 3: 1 blocking file(s) sent to their owners: tests/module/board/publication/branch/test_branch.py | workers | 🔁 |
| 2026-12-23 12:20 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 12:20 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 12:20 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2026-12-23 12:20 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-23 12:20 | Wave 6: 2 of 2 tasks done | workers | ✅ |
| 2026-12-23 12:20 | Verify 1 | verifier | ❌ 3 failures |
| 2026-12-23 12:20 | Integrate (Verify) | integrator | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 12:20 | Verify 2 | verifier | ✅ passed |
| 2026-12-23 12:20 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 6 follow-ups |
| 2026-12-23 12:20 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-23 12:20 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2026-12-23 12:20 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-23 12:46 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-23 12:46 | Verify 1 | verifier | ✅ passed |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T6.04` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-23 10:01:45 |
| 🕒 Last activity | 2026-12-23 12:46:30 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h44m44s** |
| 🤖 Time with agents working (sum of runs) | 2h38m03s |
| ⏸️ Time between runs (approvals, fixes) | 6m41s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **18.25M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 32k · 39k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 66k | 1.57M | 2.69M | **4.33M** |
| 🔵 sonnet | 0k | 103k | 935k | 4.25M | **5.29M** |
| 🟣 opus | 0k | 101k | 405k | 8.13M | **8.63M** |
| **All models** | 0k | 271k | 2.91M | 15.06M | **18.25M** |

### 1. ticket-plan · 2026-12-23 10:01:45 to 10:17:35 · ⏱️ 15m50s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 10:01:45 | 10:03:55 | 2m10s | 3 |
| Check | 10:03:56 | 10:04:06 | 0m10s | 1 |
| Plan | 10:04:06 | 10:15:41 | 11m34s | 1 |
| Write | 10:15:41 | 10:17:35 | 1m54s | 2 |

Tokens of this run: 0k · 101k · 504k · 7.10M · **7.70M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T6.04 | 🟢 haiku | 10:01:45 | 10:01:54 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ claim T6.04 | 🟢 haiku | 10:01:55 | 10:02:03 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ ticket-writer T6.04 | 🔵 sonnet | 10:02:04 | 10:03:55 | 1m51s | 0k | 13k | 107k | 642k | **763k** |
| ✅ check TICKET.md T6.04 | 🟢 haiku | 10:03:56 | 10:04:06 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ planner T6.04 | 🟣 opus | 10:04:06 | 10:15:41 | 11m34s | 0k | 85k | 234k | 6.28M | **6.60M** |
| ✅ plan.py write T6.04 | 🟢 haiku | 10:15:41 | 10:15:47 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ check PLAN.md T6.04 | 🟢 haiku | 10:15:48 | 10:17:35 | 1m47s | 0k | 1k | 33k | 35k | **70k** |

### 2. ticket-run · 2026-12-23 10:20:26 to 12:22:50 · ⏱️ 2h02m23s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 10:20:26 | 10:21:37 | 1m10s | 4 |
| Waves | 10:21:37 | 11:12:38 | 51m01s | 19 |
| Verify | 11:12:39 | 11:55:41 | 43m01s | 8 |
| Review | 11:55:41 | 12:20:12 | 24m31s | 6 |
| Finish | 12:20:12 | 12:22:50 | 2m37s | 5 |

Tokens of this run: 0k · 160k · 2.08M · 7.68M · **9.92M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.04 | 🟢 haiku | 10:20:26 | 10:20:59 | 0m32s | 0k | 3k | 36k | 36k | **75k** |
| ✅ outline 1/3 T6.04 | 🟢 haiku | 10:20:59 | 10:21:04 | 0m05s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T6.04 | 🟢 haiku | 10:20:59 | 10:21:06 | 0m06s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 3/3 T6.04 | 🟢 haiku | 10:20:59 | 10:21:37 | 0m37s | 0k | 0k | 32k | 34k | **68k** |
| ✅ K01 test-writer | 🔵 sonnet | 10:21:37 | 10:30:26 | 8m48s | 0k | 2k | 42k | 129k | **174k** |
| ✅ K02 test-writer | 🔵 sonnet | 10:21:38 | 10:30:33 | 8m54s | 0k | 4k | 53k | 138k | **197k** |
| ✅ K03 test-writer | 🔵 sonnet | 10:21:39 | 10:30:23 | 8m44s | 0k | 24k | 101k | 708k | **833k** |
| ✅ K04 test-writer | 🔵 sonnet | 10:21:39 | 10:28:13 | 6m33s | 0k | 5k | 47k | 183k | **236k** |
| ✅ integrate Waves | 🟢 haiku | 10:30:33 | 10:30:47 | 0m14s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K05 implementer | 🔵 sonnet | 10:30:49 | 10:42:14 | 11m24s | 0k | 2k | 42k | 177k | **222k** |
| ✅ integrate Waves | 🟢 haiku | 10:42:14 | 10:42:23 | 0m09s | 0k | 0k | 32k | 34k | **67k** |
| ❌ K06 implementer | 🔵 sonnet | 10:42:24 | 10:48:41 | 6m17s | 0k | 5k | 57k | 315k | **378k** |
| ✅ K02 test-writer (fix) | 🔵 sonnet | 10:48:42 | 10:50:21 | 1m38s | 0k | 1k | 42k | 134k | **178k** |
| ✅ integrate Waves | 🟢 haiku | 10:50:21 | 10:50:29 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K06 implementer | 🔵 sonnet | 10:50:31 | 10:55:49 | 5m18s | 0k | 2k | 49k | 291k | **343k** |
| ✅ integrate Waves | 🟢 haiku | 10:55:49 | 10:59:46 | 3m57s | 0k | 0k | 31k | 34k | **66k** |
| ✅ K07 implementer | 🔵 sonnet | 10:59:47 | 11:04:01 | 4m14s | 0k | 11k | 99k | 444k | **556k** |
| ✅ integrate Waves | 🟢 haiku | 11:06:27 | 11:06:37 | 0m10s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K08 implementer | 🔵 sonnet | 11:06:38 | 11:10:58 | 4m20s | 0k | 3k | 49k | 235k | **288k** |
| ✅ integrate Waves | 🟢 haiku | 11:10:59 | 11:11:08 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ K09 doc-writer | 🟢 haiku | 11:11:08 | 11:12:29 | 1m21s | 0k | 13k | 78k | 729k | **822k** |
| ✅ K10 doc-writer | 🟢 haiku | 11:11:09 | 11:12:01 | 0m52s | 0k | 8k | 54k | 381k | **443k** |
| ✅ integrate Waves | 🟢 haiku | 11:12:30 | 11:12:38 | 0m08s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 11:12:39 | 11:39:41 | 27m01s | 0k | 1k | 73k | 0k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 11:39:41 | 11:39:55 | 0m14s | 0k | 2k | 34k | 34k | **72k** |
| ✅ DOC-PLAN.md scribe (fix) | 🟢 haiku | 11:39:55 | 11:40:13 | 0m17s | 0k | 1k | 38k | 34k | **74k** |
| ✅ FIX-docs/tickets/T6.04/PROGRESS.md doc-writer (fix) | 🟢 haiku | 11:39:56 | 11:40:14 | 0m18s | 0k | 1k | 33k | 115k | **151k** |
| ✅ integrate Verify | 🟢 haiku | 11:40:15 | 11:40:24 | 0m08s | 0k | 0k | 32k | 34k | **68k** |
| ✅ integrator Verify | 🔵 sonnet | 11:40:24 | 11:40:42 | 0m17s | 0k | 1k | 52k | 172k | **227k** |
| ✅ verifier round 2 | 🟢 haiku | 11:40:42 | 11:55:29 | 14m47s | 0k | 0k | 65k | 43k | **109k** |
| ✅ verdict page 0 | 🟢 haiku | 11:55:30 | 11:55:41 | 0m11s | 0k | 2k | 33k | 34k | **70k** |
| ✅ reviewer round 1 | 🟣 opus | 11:55:41 | 11:58:13 | 2m31s | 0k | 13k | 120k | 1.64M | **1.77M** |
| ✅ K09 doc-writer (fix) | 🟢 haiku | 11:58:13 | 11:58:34 | 0m20s | 0k | 2k | 42k | 158k | **203k** |
| ✅ integrate Review | 🟢 haiku | 11:58:35 | 11:58:43 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier after review 1 | 🟢 haiku | 11:58:43 | 12:19:27 | 20m44s | 0k | 0k | 62k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 12:19:29 | 12:19:41 | 0m12s | 0k | 2k | 33k | 34k | **70k** |
| ✅ reviewer round 2 | 🟣 opus | 12:19:41 | 12:20:12 | 0m31s | 0k | 2k | 49k | 207k | **260k** |
| ✅ events T6.04 | 🟢 haiku | 12:20:12 | 12:20:23 | 0m10s | 0k | 2k | 34k | 35k | **72k** |
| ✅ scribe T6.04 | 🟢 haiku | 12:20:24 | 12:20:49 | 0m25s | 0k | 4k | 40k | 123k | **168k** |
| ✅ explainer T6.04 | 🔵 sonnet | 12:20:24 | 12:22:36 | 2m12s | 0k | 23k | 149k | 643k | **815k** |
| ✅ docs check T6.04 1 | 🟢 haiku | 12:22:36 | 12:22:43 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T6.04 | 🟢 haiku | 12:22:44 | 12:22:50 | 0m05s | 0k | 0k | 32k | 34k | **67k** |

### 3. ticket-run · 2026-12-23 12:26:40 to 12:46:30 · ⏱️ 19m49s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:26:40 | 12:27:15 | 0m35s | 4 |
| Waves | | | not run | 0 |
| Verify | 12:27:16 | 12:46:05 | 18m49s | 2 |
| Review | | | not run | 0 |
| Finish | 12:46:05 | 12:46:30 | 0m24s | 3 |

Tokens of this run: 0k · 9k · 332k · 288k · **631k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T6.04 | 🟢 haiku | 12:26:40 | 12:27:08 | 0m27s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/3 T6.04 | 🟢 haiku | 12:27:08 | 12:27:15 | 0m07s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 2/3 T6.04 | 🟢 haiku | 12:27:08 | 12:27:14 | 0m05s | 0k | 0k | 32k | 34k | **68k** |
| ✅ outline 3/3 T6.04 | 🟢 haiku | 12:27:08 | 12:27:15 | 0m06s | 0k | 0k | 32k | 34k | **68k** |
| ✅ verifier round 1 | 🟢 haiku | 12:27:16 | 12:45:53 | 18m37s | 0k | 0k | 62k | 9k | **72k** |
| ✅ verdict page 0 | 🟢 haiku | 12:45:54 | 12:46:05 | 0m10s | 0k | 2k | 33k | 34k | **70k** |
| ✅ events T6.04 | 🟢 haiku | 12:46:05 | 12:46:18 | 0m12s | 0k | 0k | 32k | 34k | **66k** |
| ✅ docs check T6.04 1 | 🟢 haiku | 12:46:19 | 12:46:24 | 0m05s | 0k | 0k | 31k | 34k | **66k** |
| 🔄 integrator finish T6.04 | 🔵 sonnet | 12:46:25 | 12:46:30 | 0m04s | 0k | 0k | 38k | 34k | **73k** |
<!-- /timings -->

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/module/board/publication/publication.py | SEPublicationCredentialMissing always says 'the pull request could not be opened', even when it is raised from the label or automerge step, after the pull request already exists. Make the cause name the step, or say 'could not be completed'. |
| src/hscaffold/module/board/publication/publication.py | _find_or_open lets SEGitHostNotFoundError from find_pull_request or open_pull_request pass through unchanged. The person then gets the host's error without being told that the branch stays pushed. Consider mapping it to SEPublicationPullRequestRefused, as is done for SEGitHostRefusedError and SEGitHostUnreachableError. |
| src/hscaffold/module/board/publication/publication.py | A host with LABELS but no AUTOMERGE whose label_pull_request degrades prints the degradation but never NO_AUTOMERGE_LINE ('will not merge by itself'). Consider printing it whenever neither the label nor the automerge setting was applied. |
| src/hscaffold/module/board/publication/publication.py | The UC ensures the label exists before it opens the pull request. The code calls ensure_label after the pull request is opened or found. The result is the same, but the order differs from the spec. Align it, or record the choice in IMPLEMENTATION.md. |
| src/hscaffold/module/board/README.md | The header still says the roadmap on the project-management tool comes later in P6, but T6.01's 'board create' is already built and listed in the note below it. Update the sentence. |
| src/hscaffold/command/README.md | 'Only these four commands of the group are built' sits beside branches, prune, create and publish, with release registered at top level. Check the count and name the commands so that the number cannot drift. |
| src/hscaffold/module/board/README.md | If you want to tighten the wording: a credential refused during the push surfaces as the host's own SEGitHostUnauthorizedError. A credential missing from the store surfaces as a SECredentialError, which the credential store raises, not the host. You could say 'the host's or the credential store's own error'. As written the sentence is accurate for the host refusal it describes. |
