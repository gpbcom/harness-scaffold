# 🎫 T9.76: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T03-10](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md)
- [📜 D67 Faster tickets with the same gates](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)
- [📌 REQ-T03-06 The CI pipeline of each host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
- [📜 D47 v2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [Git host interface, operations](../../technical/interfaces/git-host.md#operations)
- [Language pack interface, operations](../../technical/interfaces/language-pack.md#operations)
- [Configuration, git](../../technical/configuration.md#git)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2027-01-01 15:47 | Plan written: 13 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2027-01-01 15:50 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2027-01-01 21:39 | Start held: T9.75 is open in . and changes src/hscaffold/extension/pack: wait for it (area lock). | start rule | ⛔ |
| 2027-01-02 02:37 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2027-01-02 02:37 | Wave 1: 5 of 5 tasks done | workers | ✅ |
| 2027-01-02 02:37 | Integrate (Waves) | runner | ✅ 4 integrated, 0 blocked, not committed |
| 2027-01-02 02:37 | Wave 2: 4 of 4 tasks done | workers | ✅ |
| 2027-01-02 02:37 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2027-01-02 02:37 | Wave 3: 2 of 2 tasks done | workers | ✅ |
| 2027-01-02 02:37 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2027-01-02 02:37 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2027-01-02 02:37 | Wave 5: 1 of 1 tasks done | workers | ✅ |
| 2027-01-02 02:37 | Verify 1 | verifier | ❌ 2 failures |
| 2027-01-02 02:37 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2027-01-02 02:37 | Verify 2 | verifier | ✅ passed |
| 2027-01-02 02:37 | Review 1 (full) | reviewer | ⚠️ 1 blocking, 6 follow-ups |
| 2027-01-02 02:37 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2027-01-02 02:37 | Review 2 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2027-01-02 02:37 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2027-01-02 13:17 | Push approved after the code review | 👤 person | 🟢 |
| 2027-01-02 13:17 | Verify 1 | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/check.yml | The GitLab check job has no `when: always`, so it is skipped after a failed shard. The gate still holds, because automerge needs the failed shard. But it never names the missing report, as the GitHub check does. Add `when: always` (automerge stays blocked through its needs), or record the deviation. Bitbucket cannot do this (sequential steps, K10), which is accepted. |
| src/hscaffold/module/setup/generation/pipeline/render.py src/hscaffold/module/setup/README.md | `PipelineRender.shard_lacks` has no caller. Neither does the existing `rebase_lack`. The person learns of a pack that cannot split only through the render's WARNING log. The plan explicitly leaves the init summary and doctor to a follow-up, so this is accepted. Wire `shard_lacks` (and `rebase_lack`) into the init summary or doctor. Until then, soften the setup README's 'the degradation is reported rather than dropped': today only the WARNING reaches the person. |
| src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/runner/pytest-collect.txt | Once the blocking fix lands, use the same `$`-free collect line on GitHub as on GitLab and Bitbucket, so that the three hosts fail collection the same way. |
| src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/job.yml src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/job.yml src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/job.yml | The shard program hands the run command and every kept id to `sh -c` as one argument, which Linux caps at 128 KiB. A very large shard fails loudly with 'Argument list too long'. Pass the ids through "$@" or a file, on all three hosts together. |
| src/hscaffold/model/core/config/README.md src/hscaffold/model/core/config/git/exception/git_config_exceptions.py | The `SEGitConfigInvalidTestShards` row sits before `SEGitConfigInvalidSite` in the exception table, which is otherwise sorted by name. The class docstring says 'is invalid', while the README says 'is not a whole number of at least 1'. Align the two. |
| tests/extension/adapter/git/pipeline/shard/test_jobs.py tests/extension/adapter/git/pipeline/shard/test_syntax.py tests/extension/adapter/git/pipeline/shard/test_unchanged.py | `config_of` and `HOSTS` are repeated at module level in three files. Move them to one `helpers.py` in `tests/extension/adapter/git/pipeline/shard/`. |
| tests/extension/adapter/git/pipeline/shard/check/test_program.py | Optionally add an assertion that no host's `pytest-collect.txt` for GitLab or Bitbucket holds a `$`. Or run one shard through the rendered Bitbucket `export` line, so the quoting is tested end to end. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.76` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2027-01-01 15:29:13 |
| 🕒 Last activity | 2027-01-02 13:17:39 |
| ⏱️ **Overall ticket time** (first start to last activity) | **21h48m26s** |
| 🤖 Time with agents working (sum of runs) | 3h33m52s |
| ⏸️ Time between runs (approvals, fixes) | 18h14m33s |
| 🔁 Workflow runs | 4 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **16.80M** |
| 📦 Context of a step's first call (smallest · median · largest) | 31k · 32k · 43k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 67k | 1.46M | 2.46M | **3.99M** |
| 🔵 sonnet | 0k | 166k | 1.33M | 6.19M | **7.68M** |
| 🟣 opus | 0k | 147k | 386k | 4.60M | **5.13M** |
| **All models** | 0k | 381k | 3.17M | 13.25M | **16.80M** |

### 1. ticket-plan · 2027-01-01 15:29:13 to 15:48:20 · ⏱️ 19m06s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 15:29:13 | 15:31:13 | 2m00s | 3 |
| Check | 15:31:14 | 15:31:34 | 0m20s | 1 |
| Plan | 15:31:35 | 15:47:39 | 16m04s | 1 |
| Write | 15:47:39 | 15:48:20 | 0m40s | 2 |

Tokens of this run: 0k · 133k · 484k · 3.44M · **4.06M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.76 | 🟢 haiku | 15:29:13 | 15:29:20 | 0m06s | 0k | 0k | 33k | 35k | **69k** |
| ✅ claim T9.76 | 🟢 haiku | 15:29:21 | 15:30:21 | 1m00s | 0k | 0k | 33k | 35k | **69k** |
| ✅ ticket-writer T9.76 | 🔵 sonnet | 15:30:22 | 15:31:13 | 0m51s | 0k | 9k | 113k | 578k | **701k** |
| ✅ check TICKET.md T9.76 | 🟢 haiku | 15:31:14 | 15:31:34 | 0m20s | 0k | 0k | 33k | 35k | **70k** |
| ✅ planner T9.76 | 🟣 opus | 15:31:35 | 15:47:39 | 16m04s | 0k | 121k | 202k | 2.69M | **3.01M** |
| ✅ plan.py write T9.76 | 🟢 haiku | 15:47:39 | 15:47:42 | 0m03s | 0k | 0k | 32k | 35k | **68k** |
| ✅ check PLAN.md T9.76 | 🟢 haiku | 15:47:43 | 15:48:20 | 0m36s | 0k | 1k | 34k | 36k | **72k** |

### 2. ticket-run · 2027-01-01 21:38:43 to 21:39:12 · ⏱️ 0m28s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 21:38:43 | 21:39:12 | 0m28s | 1 |
| Waves | | | not run | 0 |
| Verify | | | not run | 0 |
| Review | | | not run | 0 |
| Finish | | | not run | 0 |

Tokens of this run: 0k · 3k · 35k · 35k · **74k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.76 | 🟢 haiku | 21:38:43 | 21:39:12 | 0m28s | 0k | 3k | 35k | 35k | **74k** |

### 3. ticket-run · 2027-01-02 00:04:23 to 02:40:35 · ⏱️ 2h36m12s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 00:04:23 | 00:05:21 | 0m57s | 2 |
| Waves | 00:05:22 | 00:39:41 | 34m19s | 22 |
| Verify | 00:39:41 | 01:49:38 | 1h09m56s | 7 |
| Review | 01:49:38 | 02:37:43 | 48m05s | 7 |
| Finish | 02:37:43 | 02:40:35 | 2m52s | 5 |

Tokens of this run: 0k · 233k · 2.39M · 9.58M · **12.20M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.76 | 🟢 haiku | 00:04:23 | 00:05:11 | 0m48s | 0k | 3k | 35k | 35k | **74k** |
| ✅ outline 1/1 T9.76 | 🟢 haiku | 00:05:11 | 00:05:21 | 0m09s | 0k | 2k | 33k | 34k | **70k** |
| ✅ K01 test-writer | 🔵 sonnet | 00:05:22 | 00:05:56 | 0m34s | 0k | 4k | 51k | 141k | **197k** |
| ✅ K02 test-writer | 🔵 sonnet | 00:05:22 | 00:08:27 | 3m04s | 0k | 7k | 54k | 197k | **260k** |
| ✅ K03 test-writer | 🔵 sonnet | 00:05:23 | 00:09:30 | 4m06s | 0k | 14k | 76k | 287k | **378k** |
| ✅ K04 test-writer | 🔵 sonnet | 00:05:24 | 00:07:05 | 1m41s | 0k | 14k | 84k | 525k | **625k** |
| ✅ K05 test-writer | 🔵 sonnet | 00:05:25 | 00:08:47 | 3m22s | 0k | 10k | 62k | 257k | **329k** |
| ✅ integrate Waves | 🟢 haiku | 00:09:33 | 00:09:41 | 0m07s | 0k | 0k | 32k | 34k | **67k** |
| ✅ stale waits wave 2 | 🟢 haiku | 00:09:42 | 00:09:45 | 0m03s | 0k | 0k | 32k | 34k | **66k** |
| ✅ K06 implementer | 🔵 sonnet | 00:09:47 | 00:17:09 | 7m21s | 0k | 3k | 51k | 238k | **293k** |
| ✅ K08 implementer | 🔵 sonnet | 00:09:47 | 00:19:09 | 9m21s | 0k | 16k | 191k | 821k | **1.03M** |
| ✅ K09 implementer | 🔵 sonnet | 00:09:48 | 00:13:44 | 3m55s | 0k | 10k | 73k | 274k | **359k** |
| ✅ K10 implementer | 🔵 sonnet | 00:09:49 | 00:11:49 | 2m00s | 0k | 14k | 88k | 909k | **1.01M** |
| ✅ integrate Waves | 🟢 haiku | 00:19:12 | 00:19:19 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ stale waits wave 3 | 🟢 haiku | 00:19:19 | 00:19:54 | 0m35s | 0k | 0k | 32k | 34k | **66k** |
| ✅ K07 implementer | 🔵 sonnet | 00:19:55 | 00:23:30 | 3m34s | 0k | 8k | 60k | 263k | **332k** |
| ✅ K12 doc-writer | 🟢 haiku | 00:19:56 | 00:20:37 | 0m40s | 0k | 5k | 49k | 415k | **471k** |
| ✅ integrate Waves | 🟢 haiku | 00:27:33 | 00:27:39 | 0m05s | 0k | 0k | 35k | 31k | **67k** |
| ✅ stale waits wave 4 | 🟢 haiku | 00:27:39 | 00:27:42 | 0m03s | 0k | 0k | 32k | 34k | **66k** |
| ✅ K11 implementer | 🔵 sonnet | 00:27:44 | 00:38:27 | 10m42s | 0k | 10k | 83k | 427k | **521k** |
| ✅ integrate Waves | 🟢 haiku | 00:38:27 | 00:38:33 | 0m06s | 0k | 0k | 32k | 34k | **67k** |
| ✅ stale waits wave 5 | 🟢 haiku | 00:38:34 | 00:38:37 | 0m03s | 0k | 0k | 32k | 34k | **66k** |
| ✅ K13 doc-writer | 🟢 haiku | 00:38:39 | 00:39:36 | 0m56s | 0k | 9k | 74k | 758k | **842k** |
| ✅ integrate Waves | 🟢 haiku | 00:39:36 | 00:39:41 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 1 | 🟢 haiku | 00:39:41 | 01:14:13 | 34m31s | 0k | 2k | 67k | 5k | **74k** |
| ✅ verdict page 0 | 🟢 haiku | 01:14:13 | 01:14:29 | 0m15s | 0k | 4k | 35k | 34k | **74k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 01:14:30 | 01:15:11 | 0m41s | 0k | 3k | 56k | 264k | **325k** |
| ✅ K03 test-writer (fix) | 🔵 sonnet | 01:14:30 | 01:17:38 | 3m08s | 0k | 3k | 49k | 197k | **250k** |
| ✅ integrate Verify | 🟢 haiku | 01:17:41 | 01:17:47 | 0m05s | 0k | 0k | 32k | 34k | **67k** |
| ✅ verifier round 2 | 🟢 haiku | 01:17:47 | 01:49:27 | 31m40s | 0k | 0k | 60k | 10k | **70k** |
| ✅ verdict page 0 | 🟢 haiku | 01:49:27 | 01:49:38 | 0m10s | 0k | 2k | 34k | 34k | **71k** |
| ✅ reviewer round 1 | 🟣 opus | 01:49:38 | 01:53:22 | 3m44s | 0k | 21k | 136k | 1.55M | **1.71M** |
| ✅ FIX-K09+K10+K05 implementer (fix) | 🔵 sonnet | 01:53:23 | 01:56:32 | 3m08s | 0k | 6k | 60k | 197k | **264k** |
| ✅ integrate Review | 🟢 haiku | 01:56:41 | 01:56:45 | 0m04s | 0k | 0k | 32k | 34k | **67k** |
| ✅ READMEs of review fix 1 | 🟢 haiku | 01:56:45 | 01:56:55 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ verifier after review 1 | 🟢 haiku | 01:56:55 | 02:36:36 | 39m40s | 0k | 0k | 60k | 10k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 02:36:37 | 02:36:47 | 0m10s | 0k | 2k | 34k | 34k | **71k** |
| ✅ reviewer round 2 | 🟣 opus | 02:36:47 | 02:37:43 | 0m55s | 0k | 5k | 46k | 359k | **411k** |
| ✅ events T9.76 | 🟢 haiku | 02:37:43 | 02:37:50 | 0m06s | 0k | 1k | 34k | 35k | **71k** |
| ✅ scribe T9.76 | 🟢 haiku | 02:37:51 | 02:38:10 | 0m18s | 0k | 4k | 48k | 170k | **222k** |
| ✅ explainer T9.76 | 🔵 sonnet | 02:37:51 | 02:40:27 | 2m35s | 0k | 28k | 136k | 600k | **765k** |
| ✅ docs check T9.76 1 | 🟢 haiku | 02:40:27 | 02:40:31 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| ✅ timings T9.76 | 🟢 haiku | 02:40:31 | 02:40:35 | 0m04s | 0k | 0k | 32k | 34k | **67k** |

### 4. ticket-run · 2027-01-02 12:39:34 to 13:17:39 · ⏱️ 38m05s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 12:39:34 | 12:40:28 | 0m53s | 2 |
| Waves | | | not run | 0 |
| Verify | 12:40:28 | 13:17:24 | 36m56s | 2 |
| Review | | | not run | 0 |
| Finish | 13:17:24 | 13:17:39 | 0m15s | 3 |

Tokens of this run: 0k · 11k · 262k · 192k · **466k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.76 | 🟢 haiku | 12:39:34 | 12:40:18 | 0m43s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/1 T9.76 | 🟢 haiku | 12:40:18 | 12:40:28 | 0m09s | 0k | 2k | 34k | 34k | **71k** |
| ✅ verifier round 1 | 🟢 haiku | 12:40:28 | 13:17:12 | 36m44s | 0k | 0k | 61k | 10k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 13:17:13 | 13:17:24 | 0m10s | 0k | 2k | 34k | 35k | **73k** |
| ✅ events T9.76 | 🟢 haiku | 13:17:24 | 13:17:31 | 0m07s | 0k | 0k | 33k | 35k | **68k** |
| ✅ docs check T9.76 1 | 🟢 haiku | 13:17:33 | 13:17:37 | 0m03s | 0k | 0k | 32k | 35k | **68k** |
| 🔄 integrator finish T9.76 | 🔵 sonnet | 13:17:37 | 13:17:39 | 0m02s | 0k | 0k | 29k | 6k | **35k** |
<!-- /timings -->
